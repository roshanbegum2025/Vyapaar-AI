-- Initialize MandiAI database with required extensions and basic schema

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- Create schemas for different services
CREATE SCHEMA IF NOT EXISTS voice_processing;
CREATE SCHEMA IF NOT EXISTS translation;
CREATE SCHEMA IF NOT EXISTS price_discovery;
CREATE SCHEMA IF NOT EXISTS negotiation;
CREATE SCHEMA IF NOT EXISTS trust_safety;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS financial_inclusion;
CREATE SCHEMA IF NOT EXISTS offline_mode;

-- Create common types
CREATE TYPE user_type AS ENUM ('FARMER', 'TRADER', 'BUYER', 'INSTITUTION');
CREATE TYPE verification_status AS ENUM ('UNVERIFIED', 'PHONE_VERIFIED', 'DOCUMENT_VERIFIED', 'FULLY_VERIFIED');
CREATE TYPE transaction_status AS ENUM ('INITIATED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED', 'DISPUTED');
CREATE TYPE negotiation_action AS ENUM ('OFFER', 'COUNTER_OFFER', 'ACCEPT', 'REJECT');

-- Create users table (shared across services)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    phone_number VARCHAR(15) UNIQUE NOT NULL,
    preferred_language VARCHAR(10) NOT NULL DEFAULT 'hi',
    user_type user_type NOT NULL,
    state VARCHAR(50) NOT NULL,
    district VARCHAR(100) NOT NULL,
    market VARCHAR(100) NOT NULL,
    coordinates POINT,
    trust_score DECIMAL(3,2) DEFAULT 0.00,
    verification_status verification_status DEFAULT 'UNVERIFIED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create commodities table
CREATE TABLE IF NOT EXISTS commodities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    varieties TEXT[],
    harvest_months INTEGER[],
    peak_supply_months INTEGER[],
    price_volatility_index DECIMAL(3,2),
    standard_units TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create commodity names table for multilingual support
CREATE TABLE IF NOT EXISTS commodity_names (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    commodity_id UUID REFERENCES commodities(id) ON DELETE CASCADE,
    language VARCHAR(10) NOT NULL,
    name VARCHAR(100) NOT NULL,
    regional_variants TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create markets table
CREATE TABLE IF NOT EXISTS markets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    state VARCHAR(50) NOT NULL,
    district VARCHAR(100) NOT NULL,
    coordinates POINT,
    market_type VARCHAR(50) DEFAULT 'MANDI',
    operating_hours JSONB,
    contact_info JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    buyer_id UUID REFERENCES users(id),
    seller_id UUID REFERENCES users(id),
    commodity_id UUID REFERENCES commodities(id),
    market_id UUID REFERENCES markets(id),
    quantity DECIMAL(10,2) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    agreed_price DECIMAL(10,2),
    market_price DECIMAL(10,2),
    status transaction_status DEFAULT 'INITIATED',
    payment_method VARCHAR(50),
    negotiation_data JSONB,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone_number);
CREATE INDEX IF NOT EXISTS idx_users_location ON users(state, district, market);
CREATE INDEX IF NOT EXISTS idx_users_type ON users(user_type);
CREATE INDEX IF NOT EXISTS idx_users_trust_score ON users(trust_score);

CREATE INDEX IF NOT EXISTS idx_commodities_name ON commodities(name);
CREATE INDEX IF NOT EXISTS idx_commodities_category ON commodities(category);

CREATE INDEX IF NOT EXISTS idx_commodity_names_language ON commodity_names(language);
CREATE INDEX IF NOT EXISTS idx_commodity_names_name ON commodity_names(name);

CREATE INDEX IF NOT EXISTS idx_markets_location ON markets(state, district);
CREATE INDEX IF NOT EXISTS idx_markets_coordinates ON markets USING GIST(coordinates);

CREATE INDEX IF NOT EXISTS idx_transactions_buyer ON transactions(buyer_id);
CREATE INDEX IF NOT EXISTS idx_transactions_seller ON transactions(seller_id);
CREATE INDEX IF NOT EXISTS idx_transactions_commodity ON transactions(commodity_id);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at);

-- Insert sample data for development
INSERT INTO commodities (name, category, varieties, harvest_months, peak_supply_months, price_volatility_index, standard_units) VALUES
('Rice', 'Cereals', ARRAY['Basmati', 'Non-Basmati', 'Parboiled'], ARRAY[10, 11, 12], ARRAY[11, 12, 1], 0.15, ARRAY['Quintal', 'Kg', 'Ton']),
('Wheat', 'Cereals', ARRAY['Durum', 'Emmer', 'Einkorn'], ARRAY[3, 4, 5], ARRAY[4, 5, 6], 0.12, ARRAY['Quintal', 'Kg', 'Ton']),
('Onion', 'Vegetables', ARRAY['Red', 'White', 'Yellow'], ARRAY[2, 3, 10, 11], ARRAY[3, 4, 11, 12], 0.35, ARRAY['Quintal', 'Kg']),
('Tomato', 'Vegetables', ARRAY['Round', 'Cherry', 'Roma'], ARRAY[1, 2, 3, 10, 11, 12], ARRAY[2, 3, 11, 12], 0.45, ARRAY['Quintal', 'Kg', 'Crate']),
('Cotton', 'Cash Crops', ARRAY['Kapas', 'Lint'], ARRAY[10, 11, 12], ARRAY[11, 12, 1], 0.25, ARRAY['Quintal', 'Bales']);

-- Insert multilingual commodity names
INSERT INTO commodity_names (commodity_id, language, name, regional_variants) 
SELECT c.id, 'hi', 
    CASE c.name 
        WHEN 'Rice' THEN 'चावल'
        WHEN 'Wheat' THEN 'गेहूं'
        WHEN 'Onion' THEN 'प्याज'
        WHEN 'Tomato' THEN 'टमाटर'
        WHEN 'Cotton' THEN 'कपास'
    END,
    CASE c.name
        WHEN 'Rice' THEN ARRAY['धान', 'चावल', 'भात']
        WHEN 'Wheat' THEN ARRAY['गेहूं', 'गहूं']
        WHEN 'Onion' THEN ARRAY['प्याज', 'कांदा', 'डुंगरी']
        WHEN 'Tomato' THEN ARRAY['टमाटर', 'टमाटो']
        WHEN 'Cotton' THEN ARRAY['कपास', 'रुई']
    END
FROM commodities c;

-- Insert sample markets
INSERT INTO markets (name, state, district, coordinates, operating_hours) VALUES
('Azadpur Mandi', 'Delhi', 'North Delhi', POINT(77.1734, 28.7041), '{"open": "04:00", "close": "14:00", "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]}'),
('Vashi APMC', 'Maharashtra', 'Navi Mumbai', POINT(73.0297, 19.0760), '{"open": "06:00", "close": "18:00", "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]}'),
('Koyambedu Market', 'Tamil Nadu', 'Chennai', POINT(80.1948, 13.0827), '{"open": "05:00", "close": "15:00", "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]}'),
('Gaddiannaram Market', 'Telangana', 'Hyderabad', POINT(78.4867, 17.3850), '{"open": "05:30", "close": "16:00", "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]}'),
('Yeshwanthpur APMC', 'Karnataka', 'Bangalore', POINT(77.5385, 13.0283), '{"open": "06:00", "close": "17:00", "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]}');

-- Create trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_commodities_updated_at BEFORE UPDATE ON commodities FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_markets_updated_at BEFORE UPDATE ON markets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_transactions_updated_at BEFORE UPDATE ON transactions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();