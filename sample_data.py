#!/usr/bin/env python3

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import uuid

# Sample data for products
SAMPLE_PRODUCTS = [
    {
        "id": str(uuid.uuid4()),
        "name": "iPhone 15 Pro Max",
        "description": "Latest iPhone with A17 Pro chip, titanium design, and advanced camera system",
        "price": 149999.0,
        "category": "smartphones",
        "brand": "Apple",
        "image_url": "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=400",
        "stock": 25,
        "specifications": {
            "screen_size": "6.7 inches",
            "storage": "256GB",
            "camera": "48MP Main",
            "battery": "4441 mAh"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "MacBook Pro 16-inch M3",
        "description": "Powerful laptop with M3 chip, perfect for professionals and content creators",
        "price": 299999.0,
        "category": "laptops",
        "brand": "Apple",
        "image_url": "https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=400",
        "stock": 15,
        "specifications": {
            "processor": "Apple M3 Pro",
            "memory": "18GB RAM",
            "storage": "512GB SSD",
            "display": "16.2-inch Liquid Retina XDR"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Samsung Galaxy S24 Ultra",
        "description": "Premium Android phone with S Pen, 200MP camera, and AI features",
        "price": 134999.0,
        "category": "smartphones",
        "brand": "Samsung",
        "image_url": "https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400",
        "stock": 30,
        "specifications": {
            "screen_size": "6.8 inches",
            "storage": "512GB",
            "camera": "200MP Main",
            "battery": "5000 mAh"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Dell XPS 13",
        "description": "Ultra-portable laptop with stunning InfinityEdge display",
        "price": 119999.0,
        "category": "laptops",
        "brand": "Dell",
        "image_url": "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400",
        "stock": 20,
        "specifications": {
            "processor": "Intel Core i7",
            "memory": "16GB RAM",
            "storage": "512GB SSD",
            "display": "13.4-inch FHD+"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "iPad Pro 12.9-inch",
        "description": "Powerful tablet with M2 chip and Apple Pencil support",
        "price": 109999.0,
        "category": "tablets",
        "brand": "Apple",
        "image_url": "https://images.unsplash.com/photo-1561154464-82e9adf32764?w=400",
        "stock": 18,
        "specifications": {
            "screen_size": "12.9 inches",
            "processor": "Apple M2",
            "storage": "256GB",
            "connectivity": "Wi-Fi + Cellular"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Sony WH-1000XM5",
        "description": "Industry-leading noise canceling wireless headphones",
        "price": 34999.0,
        "category": "audio",
        "brand": "Sony",
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400",
        "stock": 45,
        "specifications": {
            "type": "Over-ear",
            "battery_life": "30 hours",
            "noise_canceling": "Yes",
            "connectivity": "Bluetooth 5.2"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "AirPods Pro (2nd Generation)",
        "description": "Premium wireless earbuds with adaptive transparency and spatial audio",
        "price": 24999.0,
        "category": "audio",
        "brand": "Apple",
        "image_url": "https://images.unsplash.com/photo-1606841837239-c5a1a4a07af7?w=400",
        "stock": 50,
        "specifications": {
            "type": "In-ear",
            "battery_life": "6 hours",
            "noise_canceling": "Yes",
            "chip": "H2"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    },
    {
        "id": str(uuid.uuid4()),
        "name": "NVIDIA RTX 4090",
        "description": "Ultimate graphics card for gaming and content creation",
        "price": 179999.0,
        "category": "components",
        "brand": "NVIDIA",
        "image_url": "https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?w=400",
        "stock": 8,
        "specifications": {
            "memory": "24GB GDDR6X",
            "base_clock": "2230 MHz",
            "boost_clock": "2520 MHz",
            "power": "450W"
        },
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }
]

# Sample admin user
ADMIN_USER = {
    "id": str(uuid.uuid4()),
    "email": "admin@techstore.com",
    "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdWrpA3z.7gXm6u",  # "admin123"
    "full_name": "TechStore Admin",
    "role": "admin",
    "is_active": True,
    "created_at": datetime.now(timezone.utc),
    "updated_at": datetime.now(timezone.utc)
}

async def setup_sample_data():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["techstore_db"]
    
    # Clear existing data
    await db.products.delete_many({})
    await db.users.delete_many({})
    
    # Insert sample products
    await db.products.insert_many(SAMPLE_PRODUCTS)
    print(f"Inserted {len(SAMPLE_PRODUCTS)} sample products")
    
    # Insert admin user
    await db.users.insert_one(ADMIN_USER)
    print("Inserted admin user (email: admin@techstore.com, password: admin123)")
    
    client.close()
    print("Sample data setup complete!")

if __name__ == "__main__":
    asyncio.run(setup_sample_data())