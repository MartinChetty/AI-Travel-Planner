from langchain.tools import tool
import requests
from config.settings import RAPIDAPI_KEY
import time

# Indian city destination IDs
CITY_DEST_IDS = {
    "mumbai": "-95385",
    "delhi": "-98551",
    "bengaluru": "-96824",
    "hyderabad": "-115251",
    "jaipur": "-103889",
    "goa": "-115293",
    "ooty": "-110556",
    "manali": "-111134",
    "alleppey": "-117266",
    "kodaikanal": "-110553",
    "udaipur": "-102562",
    "coorg": "-113789",
    "pondicherry": "-115292",
    "varanasi": "-109163",
    "gulmarg": "-111111",
    "munnar": "-113790",
    "rishikesh": "-108945",
    "araku valley": "-114856",
}

# Fallback hotel recommendations for Indian cities
FALLBACK_HOTELS = {
    "mumbai": [
        {"name": "The Oberoi Mumbai", "rating": 4.8, "price": "₹18,000-28,000"},
        {"name": "ITC Grand Central", "rating": 4.7, "price": "₹15,000-25,000"},
        {"name": "Taj Mahal Hotel", "rating": 4.7, "price": "₹16,000-26,000"},
        {"name": "Ramada by Wyndham", "rating": 4.4, "price": "₹8,000-12,000"},
        {"name": "The Leela Mumbai", "rating": 4.6, "price": "₹12,000-18,000"},
    ],
    "delhi": [
        {"name": "The Taj New Delhi", "rating": 4.8, "price": "₹16,000-26,000"},
        {"name": "Oberoi New Delhi", "rating": 4.7, "price": "₹14,000-22,000"},
        {"name": "Ashok Hotel", "rating": 4.5, "price": "₹9,000-14,000"},
        {"name": "Park Hotel New Delhi", "rating": 4.4, "price": "₹7,000-11,000"},
        {"name": "Radisson Blu Delhi", "rating": 4.6, "price": "₹10,000-16,000"},
    ],
    "hyderabad": [
        {"name": "Taj Falaknuma Palace", "rating": 4.8, "price": "₹12,000-20,000"},
        {"name": "ITC Kohenur Hyderabad", "rating": 4.7, "price": "₹10,000-16,000"},
        {"name": "Novotel Hyderabad", "rating": 4.5, "price": "₹7,000-11,000"},
        {"name": "Radisson Blu Plaza", "rating": 4.4, "price": "₹6,000-9,000"},
        {"name": "Marriott Hyderabad", "rating": 4.6, "price": "₹8,000-12,000"},
    ],
    "bengaluru": [
        {"name": "The Oberoi Bengaluru", "rating": 4.8, "price": "₹12,000-18,000"},
        {"name": "ITC Kingdom of Dreams", "rating": 4.7, "price": "₹10,000-15,000"},
        {"name": "Sheraton Grand", "rating": 4.6, "price": "₹9,000-13,000"},
        {"name": "Lemon Tree Hotel", "rating": 4.3, "price": "₹5,000-8,000"},
        {"name": "Conrad Bengaluru", "rating": 4.7, "price": "₹11,000-17,000"},
    ],
    "jaipur": [
        {"name": "Rambagh Palace", "rating": 4.8, "price": "₹10,000-16,000"},
        {"name": "Oberoi Rajvilas", "rating": 4.7, "price": "₹9,000-14,000"},
        {"name": "Taj Hotel Jaipur", "rating": 4.6, "price": "₹8,000-12,000"},
        {"name": "Hotel Clarks Amer", "rating": 4.4, "price": "₹6,000-9,000"},
        {"name": "Fort Amar Vilas", "rating": 4.5, "price": "₹7,000-11,000"},
    ],
    "goa": [
        {"name": "Taj Exotica Resort", "rating": 4.8, "price": "₹12,000-20,000"},
        {"name": "The Leela Goa", "rating": 4.7, "price": "₹11,000-18,000"},
        {"name": "Radisson Blu Resort", "rating": 4.6, "price": "₹8,000-13,000"},
        {"name": "Club Mahindra Beach Resort", "rating": 4.4, "price": "₹6,000-10,000"},
        {"name": "Grand Hyatt Goa", "rating": 4.7, "price": "₹10,000-16,000"},
    ],
    "ooty": [
        {"name": "Taj Garden Retreat", "rating": 4.7, "price": "₹7,000-11,000"},
        {"name": "Savoy Hotel", "rating": 4.6, "price": "₹6,000-9,000"},
        {"name": "Fernhills Ooty", "rating": 4.5, "price": "₹5,500-8,500"},
        {"name": "Lake View Hotel", "rating": 4.3, "price": "₹4,000-6,500"},
        {"name": "Ootty Nilgiris Resort", "rating": 4.4, "price": "₹4,500-7,000"},
    ],
    "manali": [
        {"name": "The Orchard Retreat", "rating": 4.7, "price": "₹6,000-10,000"},
        {"name": "Himalayan Holiday Resorts", "rating": 4.6, "price": "₹5,000-8,000"},
        {"name": "Span Resort", "rating": 4.5, "price": "₹4,500-7,000"},
        {"name": "Dreamland Resorts", "rating": 4.3, "price": "₹3,500-5,500"},
        {"name": "The Johnson Lodge", "rating": 4.4, "price": "₹4,000-6,500"},
    ],
    "alleppey": [
        {"name": "Taj Exotica Backwaters", "rating": 4.8, "price": "₹8,000-14,000"},
        {"name": "Coconut Lagoon", "rating": 4.7, "price": "₹7,000-12,000"},
        {"name": "Kumarakom Lake Resort", "rating": 4.6, "price": "₹6,000-10,000"},
        {"name": "Spice Village Thekkady", "rating": 4.5, "price": "₹5,500-9,000"},
        {"name": "Lake Palace Houseboats", "rating": 4.4, "price": "₹4,000-7,000"},
    ],
    "kodaikanal": [
        {"name": "Taj Garden Retreat", "rating": 4.7, "price": "₹6,500-10,000"},
        {"name": "Kodai Resort", "rating": 4.5, "price": "₹5,000-8,000"},
        {"name": "Hilltop Towers", "rating": 4.4, "price": "₹4,500-7,000"},
        {"name": "Kodaikanal Golf Manor", "rating": 4.3, "price": "₹4,000-6,500"},
        {"name": "Elephant Valley Resort", "rating": 4.4, "price": "₹4,200-6,800"},
    ],
    "araku valley": [
        {"name": "Haritha Resort", "rating": 4.6, "price": "₹3,500-6,000"},
        {"name": "Araku Heritage Resort", "rating": 4.5, "price": "₹3,000-5,500"},
        {"name": "Coffee Valley Resort", "rating": 4.4, "price": "₹2,800-5,000"},
        {"name": "Tribal Village Resort", "rating": 4.3, "price": "₹2,500-4,500"},
        {"name": "Nature's Nest Resort", "rating": 4.2, "price": "₹2,200-4,000"},
    ],
    "udaipur": [
        {"name": "Taj Lake Palace", "rating": 4.9, "price": "₹15,000-25,000"},
        {"name": "Oberoi Udaipur", "rating": 4.8, "price": "₹12,000-20,000"},
        {"name": "Leela Palace Udaipur", "rating": 4.8, "price": "₹13,000-22,000"},
        {"name": "Shikarbadi Hotel", "rating": 4.6, "price": "₹8,000-13,000"},
        {"name": "Radisson Udaipur", "rating": 4.5, "price": "₹7,000-11,000"},
    ],
    "coorg": [
        {"name": "Taj Garden Retreat", "rating": 4.7, "price": "₹6,500-10,000"},
        {"name": "Evolve Back Resorts", "rating": 4.6, "price": "₹5,500-9,000"},
        {"name": "Windflower Resorts", "rating": 4.5, "price": "₹5,000-8,000"},
        {"name": "Coffee Village Resort", "rating": 4.4, "price": "₹4,500-7,000"},
        {"name": "Nature's Nest", "rating": 4.3, "price": "₹4,000-6,500"},
    ],
    "pondicherry": [
        {"name": "La Maison Rose", "rating": 4.7, "price": "₹6,000-10,000"},
        {"name": "Dupleix Hotel", "rating": 4.6, "price": "₹5,500-9,000"},
        {"name": "Promenade Hotel", "rating": 4.5, "price": "₹5,000-8,000"},
        {"name": "Fortune Pandiyan", "rating": 4.4, "price": "₹4,000-7,000"},
        {"name": "Ananda Inn", "rating": 4.3, "price": "₹3,500-6,000"},
    ],
    "varanasi": [
        {"name": "Taj Nadesar Palace", "rating": 4.8, "price": "₹8,000-13,000"},
        {"name": "Radisson Blu Varanasi", "rating": 4.6, "price": "₹6,500-10,000"},
        {"name": "Hotel Surya", "rating": 4.5, "price": "₹5,000-8,000"},
        {"name": "Bridge House Hotel", "rating": 4.3, "price": "₹3,500-5,500"},
        {"name": "Ganges View Hotel", "rating": 4.2, "price": "₹3,000-5,000"},
    ],
    "gulmarg": [
        {"name": "Khyber Himalayan Resort", "rating": 4.7, "price": "₹6,000-10,000"},
        {"name": "Meadows Gulmarg", "rating": 4.6, "price": "₹5,500-9,000"},
        {"name": "Royal Palace Hotel", "rating": 4.5, "price": "₹5,000-8,000"},
        {"name": "New Ahdoo Hotel", "rating": 4.3, "price": "₹3,500-5,500"},
        {"name": "Mountain Nook Resort", "rating": 4.2, "price": "₹3,000-5,000"},
    ],
    "munnar": [
        {"name": "Fragrant Nature Munnar", "rating": 4.7, "price": "₹6,500-10,000"},
        {"name": "Windermere Estate", "rating": 4.6, "price": "₹5,500-9,000"},
        {"name": "Tea Country Resort", "rating": 4.5, "price": "₹5,000-8,000"},
        {"name": "Mountain Club Resort", "rating": 4.4, "price": "₹4,000-6,500"},
        {"name": "Green Hills Resort", "rating": 4.3, "price": "₹3,500-5,500"},
    ],
    "rishikesh": [
        {"name": "Ananda in the Himalayas", "rating": 4.8, "price": "₹12,000-20,000"},
        {"name": "Radisson Blu Rishikesh", "rating": 4.6, "price": "₹6,000-10,000"},
        {"name": "The Yoga Capital Resort", "rating": 4.5, "price": "₹4,500-7,500"},
        {"name": "Camp Hippie Soul", "rating": 4.4, "price": "₹3,000-5,000"},
        {"name": "Riverside Ashram Stay", "rating": 4.3, "price": "₹2,500-4,500"},
    ],
}


def get_dest_id(city: str, max_retries: int = 3) -> str:
    """Get destination ID for a city with retry logic and fallback.
    
    Args:
        city: The city name to look up
        max_retries: Maximum number of retry attempts
    
    Returns:
        Destination ID string or None if all methods fail
    """
    city_lower = city.lower().strip()
    
    # Check fallback mapping first
    if city_lower in CITY_DEST_IDS:
        return CITY_DEST_IDS[city_lower]
    
    url = "https://booking-com.p.rapidapi.com/v1/hotels/locations"
    
    querystring = {
        "name": city,
        "locale": "en-gb"
    }
    
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "booking-com.p.rapidapi.com"
    }
    
    # Retry with exponential backoff
    for attempt in range(max_retries):
        try:
            response = requests.get(
                url, 
                headers=headers, 
                params=querystring,
                timeout=5
            )
            
            # Check for HTTP errors
            if response.status_code != 200:
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt)  # 1s, 2s, 4s
                    time.sleep(wait_time)
                    continue
                return None
            
            data = response.json()
            
            if not data:
                return None
            
            # Pick first matching city
            for item in data:
                if item.get("dest_type") == "city":
                    dest_id = item.get("dest_id")
                    if dest_id:
                        return str(dest_id)
            
            return None
        
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            return None
        except (requests.exceptions.ConnectionError, requests.exceptions.RequestException):
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            return None
        except Exception:
            return None
    
    return None


@tool
def search_hotels(city: str) -> str:
    """Search for hotels in a given city using the Booking.com API with fallback recommendations.
    
    Args:
        city: The city name to search for hotels.
    
    Returns:
        A formatted string with a list of available hotels with ratings and prices.
    """
    dest_id = get_dest_id(city)
    city_lower = city.lower().strip()
    
    # Try live API first
    if dest_id:
        url = "https://booking-com.p.rapidapi.com/v1/hotels/search"
        
        querystring = {
            "checkin_date": "2026-05-01",
            "checkout_date": "2026-05-05",
            "dest_type": "city",
            "dest_id": dest_id,
            "locale": "en-gb",
            "units": "metric",
            "order_by": "popularity",
            "adults_number": "2",
            "room_number": "1"
        }
        
        headers = {
            "X-RapidAPI-Key": RAPIDAPI_KEY,
            "X-RapidAPI-Host": "booking-com.p.rapidapi.com"
        }
        
        # Retry logic for search endpoint
        max_retries = 2
        for attempt in range(max_retries):
            try:
                response = requests.get(
                    url,
                    headers=headers,
                    params=querystring,
                    timeout=8
                )
                
                # Success
                if response.status_code == 200:
                    data = response.json()
                    
                    if "result" in data and data["result"]:
                        hotels = data["result"][:5]
                        result = f"🏨 Hotels in {city.title()}:\n"
                        
                        for h in hotels:
                            name = h.get("hotel_name", "Unknown")
                            rating = h.get("review_score", "N/A")
                            price = h.get("min_total_price", "N/A")
                            result += f"- {name} | ⭐ {rating} | 💰 {price}\n"
                        
                        return result
                
                # Auth/permission error - fall through to fallback
                elif response.status_code == 403:
                    break
                
                # Other HTTP errors - retry
                elif response.status_code >= 500 and attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                
                # Other client errors - fall through
                else:
                    break
            
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                break
            except (requests.exceptions.ConnectionError, requests.exceptions.RequestException):
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                break
            except Exception:
                break
    
    # Fallback: use curated recommendations
    if city_lower in FALLBACK_HOTELS:
        hotels = FALLBACK_HOTELS[city_lower]
        result = f"🏨 Popular Hotels in {city.title()} (Curated Recommendations):\n"
        
        for h in hotels:
            name = h.get("name", "Unknown")
            rating = h.get("rating", "N/A")
            price = h.get("price", "Contact hotel")
            result += f"- {name} | ⭐ {rating} | 💰 {price}\n"
        
        result += "\n💡 Note: For real-time availability and current prices, check booking sites directly.\n"
        return result
    
    # Generic fallback for unknown cities
    return (
        f"🏨 Hotels in {city.title()}:\n"
        f"Popular hotel chains: The Taj Hotels, Oberoi, ITC Hotels, Marriott, Radisson Blu, Hyatt\n"
        f"Budget options: Treebo, OYO Rooms, Lemon Tree Hotels\n"
        f"Luxury options: Taj Exotica, Leela Palaces\n\n"
        f"💡 For specific recommendations and bookings, visit:\n"
        f"- Booking.com\n"
        f"- Agoda.com\n"
        f"- MakeMyTrip.com\n"
        f"- Goibibo.com"
    )