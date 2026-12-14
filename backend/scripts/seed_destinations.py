
from app.database import SessionLocal
from app.models import Destination, Place

# Sample destination dataset
destinations_data = [

    {
        "name": "Manali",
        "state": "Himachal Pradesh",
        "country": "India",
        "description": "A beautiful hill station surrounded by mountains, rivers and valleys.",
        "category": "Hill Station",
        "best_months": "March,April,May,June,October,November",
        "min_budget": 5000,
        "max_budget": 15000,
        "recommended_days": 4,
        "latitude": 32.2432,
        "longitude": 77.1892
    },

    {
        "name": "Goa",
        "state": "Goa",
        "country": "India",
        "description": "A popular destination known for beaches, nightlife and Portuguese heritage.",
        "category": "Beach",
        "best_months": "November,December,January,February",
        "min_budget": 6000,
        "max_budget": 20000,
        "recommended_days": 4,
        "latitude": 15.4909,
        "longitude": 73.8278
    },

    {
        "name": "Jaipur",
        "state": "Rajasthan",
        "country": "India",
        "description": "The Pink City, famous for royal palaces, forts and traditional culture.",
        "category": "Heritage",
        "best_months": "October,November,December,January,February,March",
        "min_budget": 4000,
        "max_budget": 12000,
        "recommended_days": 3,
        "latitude": 26.9124,
        "longitude": 75.7873
    },

    {
        "name": "Srinagar",
        "state": "Jammu and Kashmir",
        "country": "India",
        "description": "A scenic destination known for lakes, gardens and mountain landscapes.",
        "category": "Nature",
        "best_months": "April,May,June,July,August,September",
        "min_budget": 10000,
        "max_budget": 25000,
        "recommended_days": 5,
        "latitude": 34.0837,
        "longitude": 74.7973
    },

    {
        "name": "Munnar",
        "state": "Kerala",
        "country": "India",
        "description": "A peaceful hill destination famous for tea plantations and green valleys.",
        "category": "Nature",
        "best_months": "September,October,November,December,January,February,March",
        "min_budget": 6000,
        "max_budget": 15000,
        "recommended_days": 3,
        "latitude": 10.0889,
        "longitude": 77.0595
    },

    {
        "name": "Ooty",
        "state": "Tamil Nadu",
        "country": "India",
        "description": "A hill station known for gardens, lakes and scenic mountain railways.",
        "category": "Hill Station",
        "best_months": "March,April,May,June,September,October",
        "min_budget": 5000,
        "max_budget": 12000,
        "recommended_days": 3,
        "latitude": 11.4102,
        "longitude": 76.6950
    },

    {
        "name": "Mahabaleshwar",
        "state": "Maharashtra",
        "country": "India",
        "description": "A hill station famous for strawberries, viewpoints and natural beauty.",
        "category": "Hill Station",
        "best_months": "October,November,December,January,February,March,April,May",
        "min_budget": 3000,
        "max_budget": 8000,
        "recommended_days": 2,
        "latitude": 17.9307,
        "longitude": 73.6477
    },

    {
        "name": "Varanasi",
        "state": "Uttar Pradesh",
        "country": "India",
        "description": "An ancient spiritual city famous for temples, ghats and the Ganga Aarti.",
        "category": "Spiritual",
        "best_months": "October,November,December,January,February,March",
        "min_budget": 3000,
        "max_budget": 10000,
        "recommended_days": 3,
        "latitude": 25.3176,
        "longitude": 82.9739
    }

]


# Sample tourist places dataset
places_data = {

    "Manali": [

        {
            "name": "Solang Valley",
            "description": "A scenic valley popular for adventure activities.",
            "category": "Adventure",
            "latitude": 32.3167,
            "longitude": 77.1569,
            "recommended_hours": 3
        },
        {
            "name": "Hadimba Devi Temple",
            "description": "A historic wooden temple surrounded by cedar forests.",
            "category": "Temple",
            "latitude": 32.2485,
            "longitude": 77.1804,
            "recommended_hours": 1
        },
        {
            "name": "Jogini Falls",
            "description": "A beautiful waterfall accessible through a scenic trek.",
            "category": "Waterfall",
            "latitude": 32.2756,
            "longitude": 77.1858,
            "recommended_hours": 3
        }

    ],

    "Goa": [

        {
            "name": "Baga Beach",
            "description": "A popular beach known for water sports and nightlife.",
            "category": "Beach",
            "latitude": 15.5553,
            "longitude": 73.7517,
            "recommended_hours": 3
        },
        {
            "name": "Calangute Beach",
            "description": "A popular sandy beach with restaurants and water activities.",
            "category": "Beach",
            "latitude": 15.5439,
            "longitude": 73.7553,
            "recommended_hours": 3
        },
        {
            "name": "Fort Aguada",
            "description": "A historic Portuguese fort overlooking the Arabian Sea.",
            "category": "Fort",
            "latitude": 15.4921,
            "longitude": 73.7736,
            "recommended_hours": 2
        }

    ],

    "Jaipur": [

        {
            "name": "Hawa Mahal",
            "description": "An iconic palace famous for its unique window architecture.",
            "category": "Palace",
            "latitude": 26.9239,
            "longitude": 75.8267,
            "recommended_hours": 1
        },
        {
            "name": "Amber Fort",
            "description": "A historic hilltop fort with beautiful royal architecture.",
            "category": "Fort",
            "latitude": 26.9855,
            "longitude": 75.8513,
            "recommended_hours": 3
        },
        {
            "name": "City Palace",
            "description": "A royal palace complex featuring museums and courtyards.",
            "category": "Palace",
            "latitude": 26.9258,
            "longitude": 75.8237,
            "recommended_hours": 2
        }

    ],

    "Srinagar": [

        {
            "name": "Dal Lake",
            "description": "A famous lake known for houseboats and Shikara rides.",
            "category": "Lake",
            "latitude": 34.1100,
            "longitude": 74.8500,
            "recommended_hours": 3
        },
        {
            "name": "Shalimar Bagh",
            "description": "A historic Mughal garden with fountains and greenery.",
            "category": "Garden",
            "latitude": 34.1490,
            "longitude": 74.8737,
            "recommended_hours": 2
        },
        {
            "name": "Nishat Bagh",
            "description": "A beautiful terraced garden overlooking Dal Lake.",
            "category": "Garden",
            "latitude": 34.1256,
            "longitude": 74.8814,
            "recommended_hours": 2
        }

    ],

    "Munnar": [

        {
            "name": "Tea Museum",
            "description": "A museum explaining the history and production of tea.",
            "category": "Museum",
            "latitude": 10.0967,
            "longitude": 77.0508,
            "recommended_hours": 2
        },
        {
            "name": "Mattupetty Dam",
            "description": "A scenic reservoir surrounded by hills and forests.",
            "category": "Nature",
            "latitude": 10.1067,
            "longitude": 77.1247,
            "recommended_hours": 2
        },
        {
            "name": "Eravikulam National Park",
            "description": "A national park known for mountain landscapes and wildlife.",
            "category": "Wildlife",
            "latitude": 10.1630,
            "longitude": 77.0570,
            "recommended_hours": 3
        }

    ],

    "Ooty": [

        {
            "name": "Ooty Lake",
            "description": "A scenic lake popular for boating and relaxation.",
            "category": "Lake",
            "latitude": 11.4065,
            "longitude": 76.6870,
            "recommended_hours": 2
        },
        {
            "name": "Botanical Garden",
            "description": "A large garden featuring diverse plants and flowers.",
            "category": "Garden",
            "latitude": 11.4188,
            "longitude": 76.7110,
            "recommended_hours": 2
        },
        {
            "name": "Doddabetta Peak",
            "description": "A mountain viewpoint offering panoramic views.",
            "category": "Viewpoint",
            "latitude": 11.4018,
            "longitude": 76.7350,
            "recommended_hours": 2
        }

    ],

    "Mahabaleshwar": [

        {
            "name": "Venna Lake",
            "description": "A popular lake offering boating and scenic surroundings.",
            "category": "Lake",
            "latitude": 17.9338,
            "longitude": 73.6707,
            "recommended_hours": 2
        },
        {
            "name": "Mapro Garden",
            "description": "A popular attraction known for strawberry products.",
            "category": "Food",
            "latitude": 17.9258,
            "longitude": 73.7430,
            "recommended_hours": 2
        },
        {
            "name": "Arthur Seat",
            "description": "A scenic viewpoint overlooking deep valleys.",
            "category": "Viewpoint",
            "latitude": 17.9813,
            "longitude": 73.6330,
            "recommended_hours": 2
        }

    ],

    "Varanasi": [

        {
            "name": "Kashi Vishwanath Temple",
            "description": "A famous Hindu temple dedicated to Lord Shiva.",
            "category": "Temple",
            "latitude": 25.3109,
            "longitude": 83.0107,
            "recommended_hours": 2
        },
        {
            "name": "Dashashwamedh Ghat",
            "description": "A historic riverfront ghat famous for Ganga Aarti.",
            "category": "Spiritual",
            "latitude": 25.3060,
            "longitude": 83.0106,
            "recommended_hours": 2
        },
        {
            "name": "Assi Ghat",
            "description": "A popular riverfront destination for cultural and spiritual activities.",
            "category": "Spiritual",
            "latitude": 25.2884,
            "longitude": 83.0067,
            "recommended_hours": 2
        }

    ]

}


# Insert destinations and tourist places
def seed_database():

    db = SessionLocal()

    destination_count = 0
    place_count = 0

    try:

        for data in destinations_data:

            # Check if destination already exists
            destination = db.query(Destination).filter(
                Destination.name == data["name"],
                Destination.state == data["state"],
                Destination.country == data["country"]
            ).first()

            # Insert new destination
            if destination is None:

                destination = Destination(**data)

                db.add(destination)

                db.flush()

                destination_count += 1

                print(
                    f"Destination added: {destination.name}"
                )

            else:

                print(
                    f"Destination already exists: {destination.name}"
                )

            # Get tourist places for this destination
            tourist_places = places_data.get(
                destination.name,
                []
            )

            for place_data in tourist_places:

                # Check if tourist place already exists
                existing_place = db.query(Place).filter(
                    Place.destination_id == destination.id,
                    Place.name == place_data["name"]
                ).first()

                if existing_place is None:

                    new_place = Place(
                        destination_id=destination.id,
                        **place_data
                    )

                    db.add(new_place)

                    db.flush()

                    place_count += 1

                    print(
                        f"  Place added: {new_place.name}"
                    )

        # Save all records permanently
        db.commit()

        print("\nDatabase seeding completed successfully!")
        print(f"New destinations added: {destination_count}")
        print(f"New tourist places added: {place_count}")

    except Exception as error:

        db.rollback()

        print(f"Database seeding failed: {error}")

        raise

    finally:

        db.close()

# Run the seed function
if __name__ == "__main__":

    seed_database()