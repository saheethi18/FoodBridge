"""
Database initialization and realistic initial seed script for FoodBridge.
Populates initial records ONLY when the database is empty so all dashboards,
charts, maps, and matching flows operate on genuine SQLite data.
"""

from datetime import timedelta
from models import (
    Complaint,
    Delivery,
    Donation,
    FoodRequest,
    Match,
    Notification,
    SystemSetting,
    User,
    db,
    utc_now,
)


def ensure_default_settings() -> None:
    """Create default matching weights in SystemSetting if not already present."""
    defaults = {
        "weight_expiry": "0.35",
        "weight_distance": "0.25",
        "weight_quantity": "0.25",
        "weight_priority": "0.15",
    }
    for key, val in defaults.items():
        if not SystemSetting.query.filter_by(key=key).first():
            db.session.add(SystemSetting(key=key, value=val))
    db.session.commit()


def seed_initial_data() -> None:
    """Populate realistic Bengaluru-area demo records when the database is empty."""
    ensure_default_settings()

    if User.query.first() is not None:
        return

    now = utc_now()

    # 1. Users across all 4 roles
    admin = User(
        name="Aarav Sharma",
        email="admin@foodbridge.org",
        phone="+91-98000-00001",
        role="admin",
        organization_name="FoodBridge Operations",
        organization_type="Platform Admin",
        address="MG Road, Bengaluru",
        latitude=12.9756,
        longitude=77.6066,
        verified=True,
        priority_level=5,
    )
    admin.set_password("admin123")

    donor1 = User(
        name="Priya Nair",
        email="donor@spicegarden.com",
        phone="+91-98111-11101",
        role="donor",
        organization_name="Spice Garden Kitchen",
        organization_type="Restaurant",
        address="Indiranagar 100 Feet Rd, Bengaluru",
        latitude=12.9784,
        longitude=77.6408,
        verified=True,
        priority_level=3,
    )
    donor1.set_password("donor123")

    donor2 = User(
        name="Rohan Verma",
        email="canteen@techcampus.edu",
        phone="+91-98111-11102",
        role="donor",
        organization_name="TechCampus Central Canteen",
        organization_type="College Canteen",
        address="Koramangala 4th Block, Bengaluru",
        latitude=12.9352,
        longitude=77.6245,
        verified=True,
        priority_level=3,
    )
    donor2.set_password("donor123")

    donor3 = User(
        name="Meera Kulkarni",
        email="freshmart@groceryhub.in",
        phone="+91-98111-11103",
        role="donor",
        organization_name="FreshMart Supermarket",
        organization_type="Supermarket",
        address="Jayanagar 3rd Block, Bengaluru",
        latitude=12.9299,
        longitude=77.5838,
        verified=True,
        priority_level=3,
    )
    donor3.set_password("donor123")

    receiver1 = User(
        name="Sister Theresa",
        email="hope@orphanage.org",
        phone="+91-98222-22201",
        role="receiver",
        organization_name="Hope Children's Home",
        organization_type="Orphanage",
        address="Domlur Layout, Bengaluru",
        latitude=12.9610,
        longitude=77.6387,
        verified=True,
        priority_level=5,
    )
    receiver1.set_password("receiver123")

    receiver2 = User(
        name="Karthik Rao",
        email="care@annapoornakitchen.org",
        phone="+91-98222-22202",
        role="receiver",
        organization_name="Annapoorna Community Kitchen",
        organization_type="Community Kitchen",
        address="Halasuru, Bengaluru",
        latitude=12.9817,
        longitude=77.6286,
        verified=True,
        priority_level=4,
    )
    receiver2.set_password("receiver123")

    receiver3 = User(
        name="Fatima Begum",
        email="shelter@ashrayango.org",
        phone="+91-98222-22203",
        role="receiver",
        organization_name="Ashraya Night Shelter",
        organization_type="Shelter",
        address="BTM Layout 2nd Stage, Bengaluru",
        latitude=12.9166,
        longitude=77.6101,
        verified=True,
        priority_level=4,
    )
    receiver3.set_password("receiver123")

    receiver4 = User(
        name="Vikram Joshi",
        email="pending@sevatrust.org",
        phone="+91-98222-22204",
        role="receiver",
        organization_name="Seva Charitable Trust",
        organization_type="NGO",
        address="Malleswaram, Bengaluru",
        latitude=13.0031,
        longitude=77.5643,
        verified=False,
        priority_level=3,
    )
    receiver4.set_password("receiver123")

    vol1 = User(
        name="Arjun Menon",
        email="arjun@volunteer.org",
        phone="+91-98333-33301",
        role="volunteer",
        organization_name="GreenWheels Rescue",
        organization_type="Independent Volunteer",
        address="Shivajinagar, Bengaluru",
        latitude=12.9857,
        longitude=77.6057,
        verified=True,
        priority_level=3,
    )
    vol1.set_password("volunteer123")

    vol2 = User(
        name="Sneha Patil",
        email="sneha@volunteer.org",
        phone="+91-98333-33302",
        role="volunteer",
        organization_name="RapidFood Runners",
        organization_type="Independent Volunteer",
        address="Ejipura, Bengaluru",
        latitude=12.9442,
        longitude=77.6305,
        verified=True,
        priority_level=3,
    )
    vol2.set_password("volunteer123")

    db.session.add_all([admin, donor1, donor2, donor3, receiver1, receiver2, receiver3, receiver4, vol1, vol2])
    db.session.flush()

    # 2. Donations (active available + completed historical for authentic analytics)
    d1 = Donation(
        donor_id=donor1.id,
        food_name="Cooked Basmati Rice & Dal Tadka",
        category="Cooked meals",
        quantity=50.0,
        remaining_quantity=50.0,
        unit="kg",
        preparation_time=now - timedelta(hours=1),
        expiry_time=now + timedelta(hours=4),
        pickup_deadline=now + timedelta(hours=3),
        storage_requirements="Keep hot above 60°C in insulated containers",
        is_vegetarian=True,
        description="Freshly prepared buffet surplus from corporate lunch service, untouched in stainless steel gastronorms.",
        contact_info="+91-98111-11101",
        pickup_address="Indiranagar 100 Feet Rd, Bengaluru",
        latitude=12.9784,
        longitude=77.6408,
        status="Available",
        created_at=now - timedelta(minutes=45),
    )

    d2 = Donation(
        donor_id=donor2.id,
        food_name="Vegetable Pulao & Raita Packets",
        category="Cooked meals",
        quantity=80.0,
        remaining_quantity=80.0,
        unit="meals",
        preparation_time=now - timedelta(hours=2),
        expiry_time=now + timedelta(hours=3, minutes=30),
        pickup_deadline=now + timedelta(hours=2, minutes=30),
        storage_requirements="Refrigerate below 5°C if not served within 2 hours",
        is_vegetarian=True,
        description="Individually packed hygienic meal boxes from campus seminar.",
        contact_info="+91-98111-11102",
        pickup_address="Koramangala 4th Block, Bengaluru",
        latitude=12.9352,
        longitude=77.6245,
        status="Available",
        created_at=now - timedelta(minutes=30),
    )

    d3 = Donation(
        donor_id=donor3.id,
        food_name="Fresh Bananas & Apples Crate",
        category="Fruits",
        quantity=35.0,
        remaining_quantity=35.0,
        unit="kg",
        preparation_time=now - timedelta(hours=6),
        expiry_time=now + timedelta(hours=36),
        pickup_deadline=now + timedelta(hours=18),
        storage_requirements="Cool, dry ambient storage away from direct sunlight",
        is_vegetarian=True,
        description="Grade-A surplus seasonal fruit crates with minor cosmetic blemishes.",
        contact_info="+91-98111-11103",
        pickup_address="Jayanagar 3rd Block, Bengaluru",
        latitude=12.9299,
        longitude=77.5838,
        status="Available",
        created_at=now - timedelta(hours=2),
    )

    d4 = Donation(
        donor_id=donor3.id,
        food_name="Whole Wheat Bread & Croissants",
        category="Bakery products",
        quantity=40.0,
        remaining_quantity=40.0,
        unit="packets",
        preparation_time=now - timedelta(hours=5),
        expiry_time=now + timedelta(hours=14),
        pickup_deadline=now + timedelta(hours=10),
        storage_requirements="Sealed dry food-grade crates at room temperature",
        is_vegetarian=True,
        description="End-of-day bakery batch sealed in original packaging.",
        contact_info="+91-98111-11103",
        pickup_address="Jayanagar 3rd Block, Bengaluru",
        latitude=12.9299,
        longitude=77.5838,
        status="Available",
        created_at=now - timedelta(hours=1),
    )

    # Historical / completed / in-progress donations from past few days for real chart trends
    d5 = Donation(
        donor_id=donor1.id,
        food_name="Chapati & Mixed Veg Curry",
        category="Cooked meals",
        quantity=42.0,
        remaining_quantity=0.0,
        unit="kg",
        preparation_time=now - timedelta(days=2, hours=2),
        expiry_time=now - timedelta(days=2) + timedelta(hours=5),
        pickup_deadline=now - timedelta(days=2) + timedelta(hours=4),
        storage_requirements="Hot insulated transport",
        is_vegetarian=True,
        description="Delivered dinner surplus.",
        contact_info="+91-98111-11101",
        pickup_address="Indiranagar 100 Feet Rd, Bengaluru",
        latitude=12.9784,
        longitude=77.6408,
        status="Delivered",
        created_at=now - timedelta(days=2, hours=1),
    )

    d6 = Donation(
        donor_id=donor2.id,
        food_name="Organic Potatoes & Carrots",
        category="Vegetables",
        quantity=65.0,
        remaining_quantity=0.0,
        unit="kg",
        preparation_time=now - timedelta(days=1, hours=8),
        expiry_time=now + timedelta(days=2),
        pickup_deadline=now - timedelta(days=1) + timedelta(hours=6),
        storage_requirements="Cool dry crates",
        is_vegetarian=True,
        description="Surplus kitchen produce.",
        contact_info="+91-98111-11102",
        pickup_address="Koramangala 4th Block, Bengaluru",
        latitude=12.9352,
        longitude=77.6245,
        status="Delivered",
        created_at=now - timedelta(days=1, hours=4),
    )

    d7 = Donation(
        donor_id=donor3.id,
        food_name="Pasteurized Milk Cartons",
        category="Dairy products",
        quantity=25.0,
        remaining_quantity=0.0,
        unit="packets",
        preparation_time=now - timedelta(days=3, hours=6),
        expiry_time=now - timedelta(days=3) + timedelta(hours=12),
        pickup_deadline=now - timedelta(days=3) + timedelta(hours=10),
        storage_requirements="Chilled cold-chain 2-4°C",
        is_vegetarian=True,
        description="Delivered dairy batch.",
        contact_info="+91-98111-11103",
        pickup_address="Jayanagar 3rd Block, Bengaluru",
        latitude=12.9299,
        longitude=77.5838,
        status="Delivered",
        created_at=now - timedelta(days=3, hours=3),
    )

    d8 = Donation(
        donor_id=donor1.id,
        food_name="Dry Rice & Lentils Bags",
        category="Groceries",
        quantity=30.0,
        remaining_quantity=10.0,
        unit="kg",
        preparation_time=now - timedelta(days=4),
        expiry_time=now + timedelta(days=30),
        pickup_deadline=now + timedelta(days=5),
        storage_requirements="Dry sealed pantry",
        is_vegetarian=True,
        description="Bulk dry staples partially allocated.",
        contact_info="+91-98111-11101",
        pickup_address="Indiranagar 100 Feet Rd, Bengaluru",
        latitude=12.9784,
        longitude=77.6408,
        status="Accepted",
        created_at=now - timedelta(days=4),
    )

    db.session.add_all([d1, d2, d3, d4, d5, d6, d7, d8])
    db.session.flush()

    # 3. Food Requests from Receivers
    r1 = FoodRequest(
        receiver_id=receiver1.id,
        food_category="Cooked meals",
        required_quantity=20.0,
        fulfilled_quantity=0.0,
        unit="kg",
        preferred_location="Domlur / Indiranagar",
        urgency="Critical",
        status="Pending",
        notes="Evening meal requirement for 65 children.",
        created_at=now - timedelta(hours=2),
    )

    r2 = FoodRequest(
        receiver_id=receiver2.id,
        food_category="Cooked meals",
        required_quantity=30.0,
        fulfilled_quantity=0.0,
        unit="kg",
        preferred_location="Halasuru / Central Bengaluru",
        urgency="High",
        status="Pending",
        notes="Community dinner distribution for daily wage workers.",
        created_at=now - timedelta(hours=1, minutes=30),
    )

    r3 = FoodRequest(
        receiver_id=receiver3.id,
        food_category="Fruits",
        required_quantity=25.0,
        fulfilled_quantity=0.0,
        unit="kg",
        preferred_location="BTM Layout / Jayanagar",
        urgency="Medium",
        status="Pending",
        notes="Nutrition support for shelter residents.",
        created_at=now - timedelta(hours=3),
    )

    r4 = FoodRequest(
        receiver_id=receiver3.id,
        food_category="Cooked meals",
        required_quantity=50.0,
        fulfilled_quantity=0.0,
        unit="meals",
        preferred_location="BTM Layout / Koramangala",
        urgency="High",
        status="Pending",
        notes="Dinner packets needed by 8 PM.",
        created_at=now - timedelta(minutes=50),
    )

    db.session.add_all([r1, r2, r3, r4])
    db.session.flush()

    # 4. Matches & Deliveries for completed/active workflows
    m_hist1 = Match(
        donation_id=d5.id,
        receiver_id=receiver1.id,
        allocated_quantity=42.0,
        matching_score=91.4,
        match_reason="High expiry urgency (4.5h left), short route (2.0 km), exact quantity match, priority 5 receiver.",
        distance_km=2.0,
        status="Completed",
        created_at=now - timedelta(days=2),
    )

    m_hist2 = Match(
        donation_id=d6.id,
        receiver_id=receiver3.id,
        allocated_quantity=65.0,
        matching_score=84.2,
        match_reason="Nearby receiver (2.6 km), full quantity absorbed, high urgency need.",
        distance_km=2.6,
        status="Completed",
        created_at=now - timedelta(days=1),
    )

    m_hist3 = Match(
        donation_id=d7.id,
        receiver_id=receiver2.id,
        allocated_quantity=25.0,
        matching_score=87.6,
        match_reason="Cold-chain compatible, short delivery distance (7.5 km), urgent dairy expiry.",
        distance_km=7.5,
        status="Completed",
        created_at=now - timedelta(days=3),
    )

    m_active = Match(
        donation_id=d8.id,
        receiver_id=receiver2.id,
        allocated_quantity=20.0,
        matching_score=79.5,
        match_reason="Close proximity (1.4 km), compatible staple groceries, priority 4 receiver.",
        distance_km=1.4,
        status="Accepted",
        created_at=now - timedelta(hours=3),
    )

    db.session.add_all([m_hist1, m_hist2, m_hist3, m_active])
    db.session.flush()

    del1 = Delivery(
        match_id=m_hist1.id,
        volunteer_id=vol1.id,
        pickup_time=now - timedelta(days=2) + timedelta(minutes=25),
        delivery_time=now - timedelta(days=2) + timedelta(minutes=50),
        distance=2.0,
        estimated_duration_min=12.0,
        delivery_status="Delivered",
        food_condition_confirmed=True,
        safety_notes="Hot boxes sealed and temperature verified.",
        delivery_instructions="Deliver at main gate reception.",
        created_at=now - timedelta(days=2),
    )

    del2 = Delivery(
        match_id=m_hist2.id,
        volunteer_id=vol2.id,
        pickup_time=now - timedelta(days=1) + timedelta(minutes=30),
        delivery_time=now - timedelta(days=1) + timedelta(minutes=65),
        distance=2.6,
        estimated_duration_min=15.0,
        delivery_status="Delivered",
        food_condition_confirmed=True,
        safety_notes="Fresh produce crates intact.",
        delivery_instructions="Call caretaker on arrival.",
        created_at=now - timedelta(days=1),
    )

    del3 = Delivery(
        match_id=m_hist3.id,
        volunteer_id=vol1.id,
        pickup_time=now - timedelta(days=3) + timedelta(minutes=20),
        delivery_time=now - timedelta(days=3) + timedelta(minutes=55),
        distance=7.5,
        estimated_duration_min=26.0,
        delivery_status="Delivered",
        food_condition_confirmed=True,
        safety_notes="Transported in chilled cooler bag.",
        delivery_instructions="Kitchen back entrance.",
        created_at=now - timedelta(days=3),
    )

    del4 = Delivery(
        match_id=m_active.id,
        volunteer_id=None,
        distance=1.4,
        estimated_duration_min=9.0,
        delivery_status="Assigned",
        food_condition_confirmed=False,
        delivery_instructions="Pick up from Spice Garden storage bay; drop off at Annapoorna Kitchen.",
        created_at=now - timedelta(hours=2),
    )

    db.session.add_all([del1, del2, del3, del4])

    # 5. Notifications
    db.session.add_all([
        Notification(
            user_id=receiver1.id,
            message="Urgent surplus available: 50 kg Cooked Basmati Rice & Dal Tadka (expires in ~4 hours).",
            notification_type="urgent_donation",
            is_read=False,
        ),
        Notification(
            user_id=vol1.id,
            message="New delivery task available: 20 kg Dry Rice & Lentils Bags (1.4 km).",
            notification_type="delivery",
            is_read=False,
        ),
        Notification(
            user_id=admin.id,
            message="New organization awaiting verification: Seva Charitable Trust.",
            notification_type="verification",
            is_read=False,
        ),
        Notification(
            user_id=donor1.id,
            message="Your donation 'Chapati & Mixed Veg Curry' was successfully delivered to Hope Children's Home.",
            notification_type="delivery_completed",
            is_read=True,
        ),
    ])

    # 6. Sample Complaint for Admin Console
    db.session.add(
        Complaint(
            user_id=receiver2.id,
            subject="Delayed pickup window notification",
            description="Requesting earlier SMS/in-app alert when pickup deadline is under 2 hours.",
            status="Open",
        )
    )

    db.session.commit()
