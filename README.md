# FoodBridge – Smart Food Waste Redistribution Optimizer

> **"Rescue Food. Reduce Waste. Feed Communities."**

FoodBridge is a full-stack Python/Flask web application that connects surplus food donors (restaurants, hotels, supermarkets, college canteens, event organizers) with verified receivers (NGOs, orphanages, shelters, community kitchens) and volunteer delivery partners. It uses deterministic Data Structures & Algorithms (Priority Queues, Graphs, Dijkstra's Shortest Path, Greedy Allocation, Hash Maps, Merge Sort, and FIFO Queues) to match perishable food quickly, safely, and transparently.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Objectives](#objectives)
3. [Key Features](#key-features)
4. [Technology Stack](#technology-stack)
5. [System Architecture](#system-architecture)
6. [DSA Algorithms & Complexity Analysis](#dsa-algorithms--complexity-analysis)
7. [Database Schema](#database-schema)
8. [Food Safety & Validation](#food-safety--validation)
9. [Installation & Setup](#installation--setup)
10. [Running the Application](#running-the-application)
11. [Testing Instructions](#testing-instructions)
12. [Screenshots / UI Overview](#screenshots--ui-overview)
13. [Future Enhancements](#future-enhancements)

---

## Problem Statement

Large quantities of safe, edible surplus food from restaurants, college canteens, supermarkets, and events are discarded daily, while nearby shelters, orphanages, and community kitchens face shortages. Manual coordination via phone calls or spreadsheets is too slow for perishable cooked food with short expiry windows (often 2–6 hours), leading to spoilage and missed deliveries.

## Objectives

- Build a role-based platform uniting **Donors**, **Receivers**, **Volunteers**, and **Administrators**.
- Automate donor-to-receiver matching using an explainable weighted scoring engine (Expiry Urgency 35%, Distance 25%, Quantity Fit 25%, Receiver Priority 15% — configurable by Admins).
- Enforce strict food safety checks (expiry rejection, preparation & storage capture, pickup condition confirmation).
- Optimize pickup/drop-off routes using Dijkstra's shortest path, OSRM road routing (with clearly labeled simulated fallback), and Nearest-Neighbor multi-stop ordering.
- Track real redistribution metrics and estimated environmental impact strictly from live SQLite records.

---

## Key Features

- **4 Role-Based Dashboards**: Tailored workflows for Food Donors, Receivers, Volunteers, and Administrators.
- **Intelligent Food Matching Engine**: Deterministic scoring with human-readable match explanations (`match_reason`), preventing duplicate or over-allocations and supporting partial allocations.
- **Interactive Map & Route Planner**: Leaflet.js + OpenStreetMap visualization, OSRM driving route API with Dijkstra/Haversine fallback, and multi-stop Nearest-Neighbor heuristic planner.
- **Analytics & Impact Dashboard**: Live Chart.js graphs (7-day trends, weekly redistribution, category breakdown, delivery performance) and environmental impact estimates with documented assumptions.
- **In-App Notifications & Governance**: Unread notification bell, organization verification workflow, account suspension controls, and complaint resolution console.

---

## Technology Stack

- **Backend**: Python 3, Flask, Flask-SQLAlchemy, Werkzeug password hashing
- **Database**: SQLite (`database/foodbridge.db`)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons, Chart.js, Leaflet.js + OpenStreetMap
- **Routing**: OSRM Public API + Dijkstra/Haversine fallback
- **Testing**: `pytest`

---

## System Architecture

```text
foodbridge/
├── app.py                   # Flask app factory, DB init, blueprint registration
├── config.py                # App, upload, matching weights, OSRM & impact constants
├── models.py                # SQLAlchemy ORM schema & domain constants
├── seed.py                  # Initial Bengaluru demo dataset (only if DB is empty)
├── dsa/
│   ├── priority_queue.py    # heapq min-heap for expiry & perishability priority
│   ├── graph.py             # Adjacency-list RoadGraph + Haversine distance
│   ├── dijkstra.py          # Dijkstra shortest path algorithm
│   ├── greedy_allocation.py # Greedy partial/full food allocation without duplicates
│   ├── hash_map.py          # Dictionary-based O(1) lookup registry
│   ├── sorting.py           # Recursive Merge Sort with multi-criteria comparators
│   └── queue_manager.py     # deque FIFO RequestQueue & DeliveryTaskQueue
├── algorithms/
│   ├── matching_engine.py   # Weighted scoring + DSA pipeline + DB persistence
│   ├── route_optimizer.py   # OSRM + Dijkstra fallback & Nearest-Neighbor heuristic
│   └── impact_calculator.py # Real-time SQLite KPIs, Chart.js datasets & estimates
├── routes/                  # Modular Flask blueprints (auth, donor, receiver, volunteer, admin, donations, analytics)
├── templates/               # Responsive Jinja2 + Bootstrap 5 SaaS views
├── static/                  # Custom theme CSS, JS, and uploaded food images
└── tests/                   # Unit & integration test suite
```

---

## DSA Algorithms & Complexity Analysis

| Module | Data Structure / Algorithm | Purpose in FoodBridge | Time Complexity | Space Complexity |
| :--- | :--- | :--- | :--- | :--- |
| `dsa/priority_queue.py` | Min-Heap (`heapq`) | Prioritizes donations by earliest expiry, category perishability, and urgency | `O(log N)` push/pop; `O(N log N)` drain | `O(N)` |
| `dsa/graph.py` | Adjacency List (`dict`) | Models donors & receivers as spatial graph nodes with road-adjusted weights | `O(V^2 log V)` network build; `O(1)` neighbor lookup | `O(V + E)` |
| `dsa/dijkstra.py` | Dijkstra's Algorithm (`heapq`) | Computes shortest route distance & node path between donor and receiver | `O((V + E) log V)` | `O(V)` |
| `dsa/greedy_allocation.py` | Greedy Allocation | Sorts candidates by matching score and allocates sequentially without over-allocation or duplicates | `O(R log R)` | `O(R)` |
| `dsa/hash_map.py` | Hash Map (`dict`) | Fast O(1) average lookup for donations, receivers, statuses, and users | `O(1)` average lookup; `O(N)` build | `O(N)` |
| `dsa/sorting.py` | Merge Sort | Stable sorting by nearest distance, earliest expiry, priority, quantity, or score | `O(N log N)` worst/avg/best | `O(N)` |
| `dsa/queue_manager.py` | FIFO Queue (`collections.deque`) | Processes incoming receiver requests & unassigned volunteer tasks in arrival order | `O(1)` enqueue/dequeue | `O(N)` |
| `algorithms/route_optimizer.py` | Nearest-Neighbor Heuristic | Orders multi-stop volunteer deliveries greedily *(heuristic; does not guarantee global TSP optimum)* | `O(S^2)` | `O(S)` |

---

## Database Schema

- **`users`**: `id`, `name`, `email` (unique, indexed), `password_hash`, `phone`, `role`, `organization_name`, `organization_type`, `address`, `latitude`, `longitude`, `verified`, `suspended`, `priority_level`, `created_at`
- **`donations`**: `id`, `donor_id` (FK), `food_name`, `category`, `quantity`, `remaining_quantity`, `unit`, `preparation_time`, `expiry_time`, `pickup_deadline`, `storage_requirements`, `is_vegetarian`, `description`, `image_path`, `contact_info`, `pickup_address`, `latitude`, `longitude`, `status`, `created_at`
- **`food_requests`**: `id`, `receiver_id` (FK), `food_category`, `required_quantity`, `fulfilled_quantity`, `unit`, `preferred_location`, `urgency`, `status`, `notes`, `created_at`
- **`matches`**: `id`, `donation_id` (FK), `receiver_id` (FK), `request_id` (FK), `allocated_quantity`, `matching_score`, `match_reason`, `distance_km`, `status`, `created_at`
- **`deliveries`**: `id`, `match_id` (FK), `volunteer_id` (FK), `pickup_time`, `delivery_time`, `distance`, `estimated_duration_min`, `delivery_status`, `food_condition_confirmed`, `safety_notes`, `delivery_instructions`, `created_at`
- **`notifications`**: `id`, `user_id` (FK), `message`, `notification_type`, `is_read`, `created_at`
- **`complaints`**: `id`, `user_id` (FK), `subject`, `description`, `status`, `admin_notes`, `created_at`
- **`system_settings`**: `id`, `key` (unique), `value`, `updated_at`

---

## Food Safety & Validation

- Donations with `expiry_time <= now` or `expiry_time <= preparation_time` are rejected at creation.
- Background sweep (`expire_outdated_donations`) automatically marks elapsed donations as `Expired` and prevents allocation.
- Storage temperature/handling instructions are mandatory and displayed to receivers and volunteers.
- Volunteers must check the **food condition & packaging confirmation** box before transitioning a delivery to `Picked up` or `Delivered`.
- Every page displays an advisory notice reminding participants not to rely solely on expiry timestamps.

---

## Installation & Setup

```bash
# 1. Navigate into the project directory
cd foodbridge

# 2. (Optional) Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the Application

```bash
python app.py
```

Open your browser at `http://127.0.0.1:5000`.

### Pre-Seeded Demo Credentials

| Role | Email | Password |
| :--- | :--- | :--- |
| **Food Donor** | `donor@spicegarden.com` | `donor123` |
| **Receiver (NGO)** | `hope@orphanage.org` | `receiver123` |
| **Volunteer** | `arjun@volunteer.org` | `volunteer123` |
| **Administrator** | `admin@foodbridge.org` | `admin123` |

*(You can also register brand-new accounts on `/register`.)*

---

## Testing Instructions

Run the complete unit and integration test suite with `pytest`:

```bash
pytest -v
```

Tests verify:
- `DonationPriorityQueue` ordering by expiry & perishability (`tests/test_priority_queue.py`)
- `RoadGraph` & Dijkstra shortest path & unreachable node handling (`tests/test_dijkstra.py`)
- Greedy allocation, partial allocation, duplicate prevention, Merge Sort & FIFO queues (`tests/test_allocation.py`)
- Matching score computation, expired food rejection, full end-to-end API workflow, RBAC & Nearest-Neighbor routing (`tests/test_matching.py`)
- Seeded SQLite dashboards, admin matching weight updates, and complaint persistence (`tests/test_ui_routes.py`)

---

## Screenshots / UI Overview

- **Landing Page (`/`)**: White & mint-green SaaS hero with live SQLite impact metrics.
- **Donor / Receiver / Volunteer / Admin Dashboards**: Sidebar-navigated workspaces with orange urgency indicators.
- **Matching Engine (`/matching`)**: Visualizes the `heapq` queue order and per-candidate score explanations.
- **Route Map (`/map`)**: Interactive OpenStreetMap with OSRM/Dijkstra paths and multi-stop tour optimization.
- **Analytics (`/analytics`)**: Chart.js graphs and documented environmental impact estimates.

---

## Future Enhancements

- SMS / WhatsApp alerts via Twilio for critical <2 hour expiry pickups.
- Vehicle capacity constraints (two-wheeler vs. refrigerated van) in route assignment.
- Real-time GPS live tracking via WebSockets for active volunteer deliveries.
- Barcode / batch hygiene checklist attachments for institutional food safety audits.
