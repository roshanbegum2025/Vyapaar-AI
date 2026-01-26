"""
Audio Processing Service for MandiAI
Handles audio enhancement, noise reduction, and quality improvement
"""

import asyncio
import os
import tempfile
import time
from decimal import Decimal

import librosa
import numpy as np
import soundfile as sf
from scipy import signal
import structlog

from ..models import AudioProcessingResult, AudioMetrics
from ..config import settings

logger = structlog.get_logger()


class AudioProcessingService:
    """Service for audio processing and enhancement"""
    
    def __init__(self):
        self.target_sample_rate = settings.audio_sample_rate
        self.target_channels = settings.audio_channels
    
    async def enhance_audio(self, audio_file_path: str) -> str:
        """Enhance audio quality and return path to enhanced file"""
        start_time = time.time()
        
        try:
            # Create temporary file for output
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            output_path = temp_file.name
            temp_file.close()
            
            # Load audio file
            audio_data, sample_rate = librosa.load(
                audio_file_path,
                sr=None,
                mono=(self.target_channels == 1)
            )
            
            # Apply enhancement pipeline
            enhanced_audio = await self._enhancement_pipeline(audio_data, sample_rate)
            
            # Save enhanced audio
            sf.write(
                output_path,
                enhanced_audio,
                self.target_sample_rate,
                format='WAV'
            )
            
            processing_time = time.time() - start_time
            
            logger.info(
                "audio_enhancement_completed",
                input_file=audio_file_path,
                output_file=output_path,
                processing_time=processing_time
            )
            
            return output_path
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error("audio_enhancement_failed", error=str(e), processing_time=processing_time)
            
            # Clean up on error
            if 'output_path' in locals() and os.path.exists(output_path):
                os.unlink(output_path)
            
            raise Exception(f"Audio enhancement failed: {str(e)}")
    
    async def _enhancement_pipeline(self, audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
        """Apply audio enhancement pipeline"""
        try:
            # Step 1: Resample if necessary
            if sample_rate != self.target_sample_rate:
                audio_data = librosa.resample(
                    audio_data,
                    orig_sr=sample_rate,
                    target_sr=self.target_sample_rate
                )
                sample_rate = self.target_sample_rate
            
            # Step 2: Normalize audio levels
            audio_data = await self._normalize_audio(audio_data)
            
            # Step 3: Noise reduction
            audio_data = await self._reduce_noise(audio_data, sample_rate)
            
            # Step 4: Apply high-pass filter to remove low-frequency noise
            audio_data = await self._apply_highpass_filter(audio_data, sample_rate)
            
            # Step 5: Dynamic range compression
            audio_data = await self._apply_compression(audio_data)
            
            # Step 6: Final normalization
            audio_data = await self._normalize_audio(audio_data)
            
            return audio_data
            
        except Exception as e:
            logger.error("enhancement_pipeline_failed", error=str(e))
            raise
    
    async def _normalize_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """Normalize audio levels"""
        try:
            # Calculate RMS
            rms = np.sqrt(np.mean(audio_data**2))
            
            if rms > 0:
                # Target RMS level (adjust as needed)
                target_rms = 0.1
                scaling_factor = target_rms / rms
                
                # Apply scaling with clipping protection
                normalized_audio = audio_data * scaling_factor
                normalized_audio = np.clip(normalized_audio, -0.95, 0.95)
                
                return normalized_audio
            else:
                return audio_data
                
        except Exception as e:
            logger.warning("audio_normalization_failed", error=str(e))
            return audio_data
    
    async def _reduce_noise(self, audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
        """Apply noise reduction using spectral subtraction"""
        try:
            # Simple spectral subtraction for noise reduction
            # This is a basic implementation - in production, consider using more advanced methods
            
            # Compute STFT
            stft = librosa.stft(audio_data, n_fft=2048, hop_length=512)
            magnitude = np.abs(stft)
            phase = np.angle(stft)
            
            # Estimate noise from the first few frames (assuming they contain mostly noise)
            noise_frames = min(10, magnitude.shape[1] // 4)
            noise_spectrum = np.mean(magnitude[:, :noise_frames], axis=1, keepdims=True)
            
            # Apply spectral subtraction
            alpha = 2.0  # Over-subtraction factor
            beta = 0.01  # Spectral floor factor
            
            enhanced_magnitude = magnitude - alpha * noise_spectrum
            enhanced_magnitude = np.maximum(enhanced_magnitude, beta * magnitude)
            
            # Reconstruct audio
            enhanced_stft = enhanced_magnitude * np.exp(1j * phase)
            enhanced_audio = librosa.istft(enhanced_stft, hop_length=512)
            
            return enhanced_audio
            
        except Exception as e:
            logger.warning("noise_reduction_failed", error=str(e))
            return audio_data
    
    async def _apply_highpass_filter(self, audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
        """Apply high-pass filter to remove low-frequency noise"""
        try:
            # Design high-pass filter (cutoff at 80 Hz)
            cutoff_freq = 80.0
            nyquist_freq = sample_rate / 2
            normalized_cutoff = cutoff_freq / nyquist_freq
            
            # Butterworth high-pass filter
            b, a = signal.butter(4, normalized_cutoff, btype='high')
            
            # Apply filter
            filtered_audio = signal.filtfilt(b, a, audio_data)
            
            return filtered_audio
            
        except Exception as e:
            logger.warning("highpass_filter_failed", error=str(e))
            return audio_data
    
    async def _apply_compression(self, audio_data: np.ndarray) -> np.ndarray:
        """Apply dynamic range compression"""
        try:
            # Simple compression algorithm
            threshold = 0.3
            ratio = 4.0
            
            # Find samples above threshold
            above_threshold = np.abs(audio_data) > threshold
            
            # Apply compression to samples above threshold
            compressed_audio = audio_data.copy()
            compressed_audio[above_threshold] = (
                np.sign(audio_data[above_threshold]) * 
                (threshold + (np.abs(audio_data[above_threshold]) - threshold) / ratio)
            )
            
            return compressed_audio
            
        except Exception as e:
            logger.warning("compression_failed", error=str(e))
            return audio_data
    
    async def analyze_audio_quality(self, audio_file_path: str) -> AudioMetrics:
        """Analyze audio quality metrics"""
        try:
            # Load audio
            audio_data, sample_rate = librosa.load(audio_file_path, sr=None)
            
            # Calculate metrics
            duration = len(audio_data) / sample_rate
            rms_energy = np.sqrt(np.mean(audio_data**2))
            
            # Zero crossing rate (indicator of noise/speech content)
            zcr = np.mean(librosa.feature.zero_crossing_rate(audio_data))
            
            # Spectral centroid (brightness indicator)
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio_data, sr=sample_rate))
            
            # Signal-to-noise ratio estimation
            snr = await self._estimate_snr(audio_data)
            
            # Calculate quality scores
            noise_level = Decimal(str(1.0 - min(1.0, snr / 20.0)))  # Normalize SNR to 0-1
            clarity_score = Decimal(str(min(1.0, spectral_centroid / 2000.0)))  # Normalize spectral centroid
            volume_level = Decimal(str(min(1.0, rms_energy * 10)))  # Normalize RMS energy
            
            return AudioMetrics(
                duration=duration,
                sample_rate=sample_rate,
                channels=1 if len(audio_data.shape) == 1 else audio_data.shape[1],
                bit_depth=16,  # Assuming 16-bit
                noise_level=noise_level,
                clarity_score=clarity_score,
                volume_level=volume_level
            )
            
        except Exception as e:
            logger.error("audio_quality_analysis_failed", error=str(e))
            raise Exception(f"Audio quality analysis failed: {str(e)}")
    
    async def _estimate_snr(self, audio_data: np.ndarray) -> float:
        """Estimate signal-to-noise ratio"""
        try:
            # Simple SNR estimation using energy-based approach
            # This is a basic implementation
            
            # Calculate frame energy
            frame_length = 1024
            hop_length = 512
            
            frames = librosa.util.frame(audio_data, frame_length=frame_length, hop_length=hop_length)
            frame_energy = np.sum(frames**2, axis=0)
            
            # Sort energies and assume lowest 20% are noise
            sorted_energies = np.sort(frame_energy)
            noise_threshold_idx = int(0.2 * len(sorted_energies))
            
            noise_energy = np.mean(sorted_energies[:noise_threshold_idx])
            signal_energy = np.mean(sorted_energies[noise_threshold_idx:])
            
            if noise_energy > 0:
                snr_db = 10 * np.log10(signal_energy / noise_energy)
                return max(0, snr_db)  # Ensure non-negative
            else:
                return 20.0  # High SNR if no noise detected
                
        except Exception as e:
            logger.warning("snr_estimation_failed", error=str(e))
            return 10.0  # Default moderate SNR
    
    def is_audio_file_valid(self, audio_file_path: str) -> bool:
        """Check if audio file is valid and processable"""
        try:
            # Try to load the file
            audio_data, sample_rate = librosa.load(audio_file_path, sr=None, duration=1.0)
            
            # Basic validation
            if len(audio_data) == 0:
                return False
            
            if sample_rate < 8000 or sample_rate > 48000:
                return False
            
            # Check duration
            duration = len(audio_data) / sample_rate
            if duration > settings.max_audio_duration:
                return False
            
            return True
            
        except Exception as e:
            logger.warning("audio_validation_failed", error=str(e))
            return False