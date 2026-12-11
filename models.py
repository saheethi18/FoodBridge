"""
SQLAlchemy ORM Database Models for FoodBridge.
Defines Users, Donations, FoodRequests, Matches, Deliveries,
Notifications, Complaints, and SystemSettings tables.
"""

from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


def utc_now() -> datetime:
    """Return current naive UTC datetime for consistent SQLite storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


# Allowed domain constants used for validation and UI dropdowns
USER_ROLES = ("donor", "receiver", "volunteer", "admin")

ORGANIZATION_TYPES = (
    "Restaurant",
    "Hotel",
    "Supermarket",
    "Grocery Store",
    "College Canteen",
    "Event Organizer",
    "NGO",
    "Orphanage",
    "Shelter",
    "Community Kitchen",
    "Charitable Organization",
    "Independent Volunteer",
    "Platform Admin",
)

FOOD_CATEGORIES = (
    "Cooked meals",
    "Fruits",
    "Vegetables",
    "Bakery products",
    "Dairy products",
    "Packaged food",
    "Groceries",
)

QUANTITY_UNITS = ("kg", "packets", "meals")

DONATION_STATUSES = (
    "Available",
    "Matched",
    "Accepted",
    "Pickup scheduled",
    "Picked up",
    "Delivered",
    "Expired",
    "Cancelled",
)

DELIVERY_STATUSES = (
    "Assigned",
    "Accepted",
    "Picked up",
    "In transit",
    "Delivered",
    "Failed",
)

URGENCY_LEVELS = ("Low", "Medium", "High", "Critical")


class User(db.Model):
    """Represents donors, receivers, volunteers, and administrators."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    role = db.Column(db.String(30), nullable=False, index=True)
    organization_name = db.Column(db.String(160), nullable=True)
    organization_type = db.Column(db.String(80), nullable=True)
    address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False, default=12.9716)
    longitude = db.Column(db.Float, nullable=False, default=77.5946)
    verified = db.Column(db.Boolean, nullable=False, default=False, index=True)
    suspended = db.Column(db.Boolean, nullable=False, default=False, index=True)
    priority_level = db.Column(db.Integer, nullable=False, default=3)  # 1 (low) to 5 (highest need)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    # Relationships
    donations = db.relationship("Donation", back_populates="donor", lazy="dynamic", cascade="all, delete-orphan")
    food_requests = db.relationship("FoodRequest", back_populates="receiver", lazy="dynamic", cascade="all, delete-orphan")
    matches_received = db.relationship("Match", back_populates="receiver", lazy="dynamic")
    deliveries_assigned = db.relationship("Delivery", back_populates="volunteer", lazy="dynamic")
    notifications = db.relationship("Notification", back_populates="user", lazy="dynamic", cascade="all, delete-orphan")
    complaints = db.relationship("Complaint", back_populates="user", lazy="dynamic", cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        """Hash and store the user's password securely."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verify plaintext password against stored hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self, include_contact: bool = True) -> dict:
        """Serialize user model to a JSON-safe dictionary."""
        data = {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "organization_name": self.organization_name or self.name,
            "organization_type": self.organization_type or "",
            "address": self.address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "verified": self.verified,
            "suspended": self.suspended,
            "priority_level": self.priority_level,
            "created_at": self.created_at.isoformat(),
        }
        if include_contact:
            data["email"] = self.email
            data["phone"] = self.phone
        return data


class Donation(db.Model):
    """Represents a surplus food listing posted by a Food Donor."""

    __tablename__ = "donations"

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    food_name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(60), nullable=False, index=True)
    quantity = db.Column(db.Float, nullable=False)
    remaining_quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False, default="kg")
    preparation_time = db.Column(db.DateTime, nullable=False)
    expiry_time = db.Column(db.DateTime, nullable=False, index=True)
    pickup_deadline = db.Column(db.DateTime, nullable=False)
    storage_requirements = db.Column(db.String(200), nullable=False)
    is_vegetarian = db.Column(db.Boolean, nullable=False, default=True)
    description = db.Column(db.Text, nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    contact_info = db.Column(db.String(150), nullable=False)
    pickup_address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Available", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now, index=True)

    __table_args__ = (
        db.CheckConstraint("quantity > 0", name="check_donation_quantity_positive"),
        db.CheckConstraint("remaining_quantity >= 0", name="check_remaining_quantity_non_negative"),
    )

    donor = db.relationship("User", back_populates="donations")
    matches = db.relationship("Match", back_populates="donation", lazy="dynamic", cascade="all, delete-orphan")

    def is_expired(self, ref_time: datetime | None = None) -> bool:
        """Check whether the donation has passed its expiry time."""
        now = ref_time or utc_now()
        return self.expiry_time <= now

    def hours_until_expiry(self, ref_time: datetime | None = None) -> float:
        """Return hours remaining until expiry (negative if already expired)."""
        now = ref_time or utc_now()
        return round((self.expiry_time - now).total_seconds() / 3600.0, 2)

    def can_be_modified(self) -> bool:
        """Donors can only edit or cancel donations not yet accepted or collected."""
        return self.status in ("Available", "Matched")

    def to_kg_estimate(self, amount: float | None = None) -> float:
        """Convert quantity to approximate kilograms for analytics impact reporting."""
        qty = self.quantity if amount is None else amount
        if self.unit == "kg":
            return qty
        if self.unit == "meals":
            return qty * 0.40  # ~400g per meal estimate
        if self.unit == "packets":
            return qty * 0.50  # ~500g per packet estimate
        return qty

    def to_dict(self) -> dict:
        """Serialize donation record to JSON-safe dictionary."""
        hours_left = self.hours_until_expiry()
        return {
            "id": self.id,
            "donor_id": self.donor_id,
            "donor_name": self.donor.organization_name or self.donor.name if self.donor else "",
            "food_name": self.food_name,
            "category": self.category,
            "quantity": round(self.quantity, 2),
            "remaining_quantity": round(self.remaining_quantity, 2),
            "unit": self.unit,
            "preparation_time": self.preparation_time.isoformat(),
            "expiry_time": self.expiry_time.isoformat(),
            "pickup_deadline": self.pickup_deadline.isoformat(),
            "hours_until_expiry": hours_left,
            "is_urgent": 0 < hours_left <= 6.0,
            "is_expired": hours_left <= 0,
            "storage_requirements": self.storage_requirements,
            "is_vegetarian": self.is_vegetarian,
            "description": self.description or "",
            "image_path": self.image_path or "",
            "contact_info": self.contact_info,
            "pickup_address": self.pickup_address,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }


class FoodRequest(db.Model):
    """Represents a food demand request created by a Receiver organization."""

    __tablename__ = "food_requests"

    id = db.Column(db.Integer, primary_key=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    food_category = db.Column(db.String(60), nullable=False, index=True)
    required_quantity = db.Column(db.Float, nullable=False)
    fulfilled_quantity = db.Column(db.Float, nullable=False, default=0.0)
    unit = db.Column(db.String(20), nullable=False, default="kg")
    preferred_location = db.Column(db.String(255), nullable=False)
    urgency = db.Column(db.String(20), nullable=False, default="Medium", index=True)
    status = db.Column(db.String(30), nullable=False, default="Pending", index=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    __table_args__ = (
        db.CheckConstraint("required_quantity > 0", name="check_request_quantity_positive"),
        db.CheckConstraint("fulfilled_quantity >= 0", name="check_fulfilled_quantity_non_negative"),
    )

    receiver = db.relationship("User", back_populates="food_requests")

    @property
    def remaining_needed(self) -> float:
        return max(0.0, round(self.required_quantity - self.fulfilled_quantity, 2))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "receiver_id": self.receiver_id,
            "receiver_name": self.receiver.organization_name or self.receiver.name if self.receiver else "",
            "food_category": self.food_category,
            "required_quantity": round(self.required_quantity, 2),
            "fulfilled_quantity": round(self.fulfilled_quantity, 2),
            "remaining_needed": self.remaining_needed,
            "unit": self.unit,
            "preferred_location": self.preferred_location,
            "urgency": self.urgency,
            "status": self.status,
            "notes": self.notes or "",
            "created_at": self.created_at.isoformat(),
        }


class Match(db.Model):
    """Represents a matching allocation between a Donation and a Receiver."""

    __tablename__ = "matches"

    id = db.Column(db.Integer, primary_key=True)
    donation_id = db.Column(db.Integer, db.ForeignKey("donations.id", ondelete="CASCADE"), nullable=False, index=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    request_id = db.Column(db.Integer, db.ForeignKey("food_requests.id", ondelete="SET NULL"), nullable=True)
    allocated_quantity = db.Column(db.Float, nullable=False)
    matching_score = db.Column(db.Float, nullable=False, index=True)
    match_reason = db.Column(db.Text, nullable=False)
    distance_km = db.Column(db.Float, nullable=False, default=0.0)
    status = db.Column(db.String(30), nullable=False, default="Proposed", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    __table_args__ = (
        db.CheckConstraint("allocated_quantity > 0", name="check_allocated_quantity_positive"),
    )

    donation = db.relationship("Donation", back_populates="matches")
    receiver = db.relationship("User", back_populates="matches_received")
    request = db.relationship("FoodRequest")
    deliveries = db.relationship("Delivery", back_populates="match", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "donation_id": self.donation_id,
            "food_name": self.donation.food_name if self.donation else "",
            "food_category": self.donation.category if self.donation else "",
            "unit": self.donation.unit if self.donation else "kg",
            "donor_name": (self.donation.donor.organization_name or self.donation.donor.name)
            if self.donation and self.donation.donor
            else "",
            "receiver_id": self.receiver_id,
            "receiver_name": (self.receiver.organization_name or self.receiver.name) if self.receiver else "",
            "request_id": self.request_id,
            "allocated_quantity": round(self.allocated_quantity, 2),
            "matching_score": round(self.matching_score, 2),
            "match_reason": self.match_reason,
            "distance_km": round(self.distance_km, 2),
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }


class Delivery(db.Model):
    """Tracks volunteer pickup and delivery logistics for an accepted Match."""

    __tablename__ = "deliveries"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True)
    volunteer_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    pickup_time = db.Column(db.DateTime, nullable=True)
    delivery_time = db.Column(db.DateTime, nullable=True)
    distance = db.Column(db.Float, nullable=False, default=0.0)
    estimated_duration_min = db.Column(db.Float, nullable=True)
    delivery_status = db.Column(db.String(30), nullable=False, default="Assigned", index=True)
    food_condition_confirmed = db.Column(db.Boolean, nullable=False, default=False)
    safety_notes = db.Column(db.Text, nullable=True)
    delivery_instructions = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    match = db.relationship("Match", back_populates="deliveries")
    volunteer = db.relationship("User", back_populates="deliveries_assigned")

    def to_dict(self) -> dict:
        donation = self.match.donation if self.match else None
        receiver = self.match.receiver if self.match else None
        return {
            "id": self.id,
            "match_id": self.match_id,
            "volunteer_id": self.volunteer_id,
            "volunteer_name": self.volunteer.name if self.volunteer else "Unassigned",
            "food_name": donation.food_name if donation else "",
            "allocated_quantity": round(self.match.allocated_quantity, 2) if self.match else 0,
            "unit": donation.unit if donation else "kg",
            "storage_requirements": donation.storage_requirements if donation else "",
            "pickup_address": donation.pickup_address if donation else "",
            "pickup_lat": donation.latitude if donation else None,
            "pickup_lng": donation.longitude if donation else None,
            "dropoff_address": receiver.address if receiver else "",
            "dropoff_lat": receiver.latitude if receiver else None,
            "dropoff_lng": receiver.longitude if receiver else None,
            "receiver_name": (receiver.organization_name or receiver.name) if receiver else "",
            "pickup_time": self.pickup_time.isoformat() if self.pickup_time else None,
            "delivery_time": self.delivery_time.isoformat() if self.delivery_time else None,
            "distance": round(self.distance, 2),
            "estimated_duration_min": round(self.estimated_duration_min, 1) if self.estimated_duration_min else None,
            "delivery_status": self.delivery_status,
            "food_condition_confirmed": self.food_condition_confirmed,
            "safety_notes": self.safety_notes or "",
            "delivery_instructions": self.delivery_instructions or "",
            "created_at": self.created_at.isoformat(),
        }


class Notification(db.Model):
    """In-app notifications for donors, receivers, volunteers, and admins."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    message = db.Column(db.String(500), nullable=False)
    notification_type = db.Column(db.String(50), nullable=False, default="info")
    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="notifications")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "message": self.message,
            "notification_type": self.notification_type,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
        }


class Complaint(db.Model):
    """User-submitted issues, food quality reports, or platform complaints."""

    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject = db.Column(db.String(160), nullable=False, default="General Issue")
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Open", index=True)
    admin_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="complaints")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.name if self.user else "",
            "user_role": self.user.role if self.user else "",
            "subject": self.subject,
            "description": self.description,
            "status": self.status,
            "admin_notes": self.admin_notes or "",
            "created_at": self.created_at.isoformat(),
        }


class SystemSetting(db.Model):
    """Key-value configuration table for admin-tunable platform settings."""

    __tablename__ = "system_settings"

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(80), unique=True, nullable=False, index=True)
    value = db.Column(db.String(200), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)
