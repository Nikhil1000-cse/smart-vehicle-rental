import requests

FASTAPI_URL = "http://127.0.0.1:8000"


def get_all_vehicles(
    location=None,
    brand=None,
    fuel_type=None,
    transmission=None,
    min_price=None,
    max_price=None,
    token=None,
):
    """
    Get all vehicles or filtered vehicles from FastAPI.
    """

    url = f"{FASTAPI_URL}/vehicles/"

    params = {}

    # ---------------------------------------------------------
    # Only send values which actually contain something
    # ---------------------------------------------------------

    if location:
        params["location"] = location.strip()

    if brand:
        params["brand"] = brand.strip()

    if fuel_type:
        params["fuel_type"] = fuel_type.strip()

    if transmission:
        params["transmission"] = transmission.strip()

    if min_price not in [None, ""]:
        params["min_price"] = min_price

    if max_price not in [None, ""]:
        params["max_price"] = max_price

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    print("=" * 60)
    print("GET ALL / FILTER VEHICLES")
    print("URL:", url)
    print("PARAMS:", params)
    print("=" * 60)

    try:

        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=10,
        )

        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code == 200:
            return response.json()

        return {
            "success": False,
            "error": response.text,
            "status_code": response.status_code,
        }

    except requests.RequestException as e:

        print("VEHICLE API ERROR:", str(e))

        return {
            "success": False,
            "error": str(e),
        }

# ============================================================
# FILTER / SEARCH VEHICLES
# ============================================================

def search_vehicles(
    token=None,
    brand="",
    model="",
    fuel_type="",
    transmission="",
    seating_capacity="",
    min_price="",
    max_price="",
    location="",
):

    try:

        headers = {}

        if token:

            headers["Authorization"] = (
                f"Bearer {token}"
            )

        params = {}

        if brand:
            params["brand"] = brand

        if model:
            params["model"] = model

        if fuel_type:
            params["fuel_type"] = fuel_type

        if transmission:
            params["transmission"] = transmission

        if seating_capacity:
            params["seating_capacity"] = seating_capacity

        if min_price:
            params["min_price"] = min_price

        if max_price:
            params["max_price"] = max_price

        if location:
            params["location"] = location

        print("=" * 60)
        print("FILTER VEHICLES")
        print("PARAMETERS:", params)
        print("=" * 60)

        response = requests.get(
            f"{FASTAPI_URL}/vehicle/search",
            headers=headers,
            params=params,
            timeout=10,
        )

        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json(),
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to filter vehicles."
            )

        except Exception:

            error = "Unable to filter vehicles."

        return {
            "success": False,
            "data": [],
            "error": error,
        }

    except requests.RequestException as e:

        print("FILTER VEHICLES ERROR:", e)

        return {
            "success": False,
            "data": [],
            "error": str(e),
        }


def get_vehicle(vehicle_id):
    try:
        response = requests.get(
            f"{FASTAPI_URL}/vehicles/{vehicle_id}"
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print("Error:", e)
        return None

def create_booking(
    token,
    vehicle_id,
    start_date,
    end_date,
    coupon_code=None
):
    url = f"{FASTAPI_URL}/bookings/"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    payload = {
        "vehicle_id": vehicle_id,
        "start_date": start_date,
        "end_date": end_date,
        "coupon_code": coupon_code if coupon_code else None
    }

    try:

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=10
        )

        print("CREATE BOOKING STATUS:", response.status_code)
        print("CREATE BOOKING RESPONSE:", response.text)

        if response.status_code in (200, 201):

            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to create booking."
            )
        except Exception:
            error = response.text

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("BOOKING CONNECTION ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }
    

def login_user(email, password):

    try:

        response = requests.post(
            f"{FASTAPI_URL}/auth/login",
            data={
                "username": email,
                "password": password
            },
            timeout=10
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:

            error = response.json().get(
                "detail",
                "Invalid email or password."
            )

        except ValueError:

            error = "Login failed."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }


def register_user(
    full_name,
    email,
    phone,
    city,
    password,
    role
):

    try:

        response = requests.post(
            f"{FASTAPI_URL}/auth/register",
            json={
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "city": city,
                "password": password,
                "role": role
            }
        )

        if response.status_code == 201:

            return {
                "success": True,
                "data": response.json()
            }

        try:

            error_data = response.json()

            error = error_data.get(
                "detail",
                "Registration failed."
            )

        except ValueError:

            error = "Registration failed."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }


def get_current_user(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/auth/me",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10
        )

        print("=" * 60)
        print("TOKEN SENT FROM DJANGO:")
        print(token)
        print("=" * 60)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": response.text
        }

    except Exception as e:

        print("EXCEPTION:", e)

        return {
            "success": False,
            "error": str(e)
        }


def get_customer_dashboard(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/dashboard/customer",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": "Unable to load dashboard."
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }

def get_owner_dashboard(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/dashboard/owner",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        if response.status_code == 401:

            return {
                "success": False,
                "error": "Your session has expired. Please login again."
            }

        return {
            "success": False,
            "error": "Unable to load owner dashboard."
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }


def get_my_bookings(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/bookings/my",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        if response.status_code == 401:

            return {
                "success": False,
                "error": "Your session has expired. Please login again."
            }

        return {
            "success": False,
            "error": "Unable to load bookings."
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }



def get_owner_bookings(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/bookings/owner",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print("OWNER BOOKINGS STATUS:", response.status_code)
        print("OWNER BOOKINGS RESPONSE:", response.text)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": response.text
        }

    except requests.RequestException as e:

        print("OWNER BOOKINGS ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI."
        }


def accept_booking_api(token, booking_id):

    try:

        response = requests.put(
            f"{FASTAPI_URL}/bookings/{booking_id}/accept",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": response.json().get(
                "detail",
                "Unable to accept booking."
            )
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }


def reject_booking_api(token, booking_id):

    try:

        response = requests.put(
            f"{FASTAPI_URL}/bookings/{booking_id}/reject",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": response.json().get(
                "detail",
                "Unable to reject booking."
            )
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }

def cancel_booking_api(
    token,
    booking_id,
    cancellation_reason=""
):
    """
    Cancel a customer booking through FastAPI.
    """

    try:

        response = requests.put(
            f"{FASTAPI_URL}/bookings/{booking_id}/cancel",
            json={
                "status": "Cancelled",
                "cancellation_reason": (
                    cancellation_reason
                    if cancellation_reason
                    else "Cancelled by customer"
                )
            },
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10
        )

        print("=" * 60)
        print("CANCEL BOOKING API")
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        # =====================================================
        # SUCCESS
        # =====================================================

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        # =====================================================
        # FASTAPI ERROR
        # =====================================================

        try:

            error_data = response.json()

            error_message = error_data.get(
                "detail",
                "Unable to cancel booking."
            )

        except ValueError:

            error_message = response.text

        return {
            "success": False,
            "error": error_message
        }

    except requests.RequestException as e:

        print(
            "CANCEL BOOKING CONNECTION ERROR:",
            e
        )

        return {
            "success": False,
            "error": (
                "Unable to connect to FastAPI server."
            )
        }


def create_vehicle(vehicle_data, token):

    try:

        response = requests.post(
            f"{FASTAPI_URL}/vehicles/",
            json=vehicle_data,
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print("CREATE VEHICLE STATUS:", response.status_code)
        print("CREATE VEHICLE RESPONSE:", response.text)

        if response.status_code == 201:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": response.text
        }

    except requests.RequestException as e:

        print("CREATE VEHICLE ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI."
        }


def upload_vehicle_images(vehicle_id, image_files, token):

    try:

        files = []

        for image in image_files:

            files.append(
                (
                    "files",
                    (
                        image.name,
                        image.read(),
                        image.content_type
                    )
                )
            )

        response = requests.post(
            f"{FASTAPI_URL}/vehicles/{vehicle_id}/images",
            files=files,
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print("IMAGE UPLOAD STATUS:", response.status_code)
        print("IMAGE UPLOAD RESPONSE:", response.text)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to upload images."
            )

        except ValueError:

            error = "Unable to upload images."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("IMAGE UPLOAD ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI."
        }


def get_my_vehicles(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/vehicles/my",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print("MY VEHICLES STATUS:", response.status_code)
        print("MY VEHICLES RESPONSE:", response.text)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "data": [],
            "error": response.text
        }

    except requests.RequestException as e:

        print("MY VEHICLES ERROR:", e)

        return {
            "success": False,
            "data": [],
            "error": "Unable to connect to FastAPI."
        }


def update_vehicle_api(vehicle_id, vehicle_data, token):

    try:

        response = requests.put(
            f"{FASTAPI_URL}/vehicles/{vehicle_id}",
            json=vehicle_data,
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print("UPDATE VEHICLE STATUS:", response.status_code)
        print("UPDATE VEHICLE RESPONSE:", response.text)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to update vehicle."
            )

        except ValueError:

            error = "Unable to update vehicle."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("UPDATE VEHICLE ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI."
        }


def delete_vehicle_api(vehicle_id, token):

    try:

        response = requests.delete(
            f"{FASTAPI_URL}/vehicles/{vehicle_id}",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print("DELETE VEHICLE STATUS:", response.status_code)
        print("DELETE VEHICLE RESPONSE:", response.text)

        if response.status_code == 204:

            return {
                "success": True
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to delete vehicle."
            )

        except ValueError:

            error = "Unable to delete vehicle."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("DELETE VEHICLE ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI."
        }


def delete_vehicle_image_api(
    vehicle_id,
    image_path,
    token
):

    try:

        response = requests.delete(
            f"{FASTAPI_URL}/vehicles/{vehicle_id}/images",
            params={
                "image_path": image_path
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print(
            "DELETE IMAGE STATUS:",
            response.status_code
        )

        print(
            "DELETE IMAGE RESPONSE:",
            response.text
        )

        if response.status_code == 200:

            return {
                "success": True
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to delete image."
            )

        except ValueError:

            error = "Unable to delete image."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("DELETE IMAGE ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI."
        }

def pay_booking_api(
    booking_id,
    payment_method,
    token
):
    url = f"{FASTAPI_URL}/payments/pay/{booking_id}"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    payload = {
        "payment_method": payment_method
    }

    try:

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=10
        )

        print("PAYMENT STATUS:", response.status_code)
        print("PAYMENT RESPONSE:", response.text)

        if response.status_code in (200, 201):

            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Payment failed."
            )
        except Exception:
            error = response.text

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("PAYMENT CONNECTION ERROR:", e)

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }

def get_my_payments_api(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/payments/my",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        print(
            "MY PAYMENTS STATUS:",
            response.status_code
        )

        if response.status_code == 200:
            return response.json()

        print(
            "MY PAYMENTS ERROR:",
            response.text
        )

        return []

    except requests.RequestException as e:

        print(
            "MY PAYMENTS CONNECTION ERROR:",
            e
        )

        return []


def get_owner_payments(token):

    url = f"{FASTAPI_URL}/payments/owner"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to load owner payments."
            )
        except Exception:
            error = "Unable to load owner payments."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": f"FastAPI connection error: {str(e)}"
        }


def get_payment_details_api(
    payment_id,
    token
):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/payments/{payment_id}",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code == 200:
            return response.json()

        print(
            "PAYMENT DETAILS ERROR:",
            response.status_code,
            response.text
        )

        return None

    except requests.RequestException as e:

        print(
            "PAYMENT DETAILS CONNECTION ERROR:",
            e
        )

        return None


def create_review(
    token,
    booking_id,
    vehicle_id,
    rating,
    review
):

    url = f"{FASTAPI_URL}/reviews/"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    data = {
        "booking_id": booking_id,
        "vehicle_id": vehicle_id,
        "rating": rating,
        "review": review
    }

    try:

        response = requests.post(
            url,
            json=data,
            headers=headers,
            timeout=10
        )

        if response.status_code == 201:

            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to submit review."
            )
        except Exception:
            error = "Unable to submit review."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}"
        }


def get_my_reviews(token):

    url = f"{FASTAPI_URL}/reviews/my"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to load reviews."
            )
        except Exception:
            error = "Unable to load reviews."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}"
        }


def update_review_api(
    token,
    review_id,
    rating,
    review
):

    url = f"{FASTAPI_URL}/reviews/{review_id}"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    data = {
        "rating": rating,
        "review": review
    }

    try:

        response = requests.put(
            url,
            json=data,
            headers=headers,
            timeout=10
        )

        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to update review."
            )
        except Exception:
            error = "Unable to update review."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}"
        }


def delete_review_api(
    token,
    review_id
):

    url = f"{FASTAPI_URL}/reviews/{review_id}"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.delete(
            url,
            headers=headers,
            timeout=10
        )

        if response.status_code == 200:
            return {
                "success": True
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to delete review."
            )
        except Exception:
            error = "Unable to delete review."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}"
        }


def get_vehicle_reviews(vehicle_id):

    url = f"{FASTAPI_URL}/reviews/vehicle/{vehicle_id}"

    try:
        response = requests.get(
            url,
            timeout=10
        )

        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to load vehicle reviews."
            )
        except Exception:
            error = "Unable to load vehicle reviews."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}"
        }


def get_admin_users(
    token,
    search="",
    role="",
    status="",
    page=1,
    limit=10,
):
    try:
        response = requests.get(
            f"{FASTAPI_URL}/admin/users",
            headers={
                "Authorization": f"Bearer {token}"
            },
            params={
                "search": search,
                "role": role,
                "status": status,
                "page": page,
                "limit": limit,
            },
            timeout=10,
        )

        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to load users."
            )
        except Exception:
            error = "Unable to load users."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# ADMIN USER DETAILS
# ============================================================

def get_user_details(token, user_id):

    url = f"{FASTAPI_URL}/admin/users/{user_id}"

    print("=" * 60)
    print("ADMIN USER DETAILS API")
    print("URL:", url)
    print("USER ID:", user_id)
    print("=" * 60)

    try:

        response = requests.get(
            url,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json(),
            }

        try:

            error_data = response.json()

            error = error_data.get(
                "detail",
                "Unable to load user details."
            )

        except Exception:

            error = response.text or \
                "Unable to load user details."

        return {
            "success": False,
            "error": error,
            "status_code": response.status_code,
        }

    except requests.RequestException as e:

        print("=" * 60)
        print("ADMIN USER DETAILS REQUEST ERROR")
        print(e)
        print("=" * 60)

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}",
        }


# ============================================================
# DELETE ADMIN USER
# ============================================================

def delete_admin_user_api(token, user_id):

    url = f"{FASTAPI_URL}/admin/users/{user_id}"

    print("=" * 60)
    print("ADMIN DELETE USER API")
    print("URL:", url)
    print("USER ID:", user_id)
    print("=" * 60)

    try:

        response = requests.delete(
            url,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        # FastAPI may return either:
        # 200 OK
        # or
        # 204 NO CONTENT

        if response.status_code in (200, 204):

            return {
                "success": True,
                "message": "User deleted successfully.",
            }

        try:

            error_data = response.json()

            error = error_data.get(
                "detail",
                "Unable to delete user."
            )

        except Exception:

            error = response.text or \
                "Unable to delete user."

        return {
            "success": False,
            "error": error,
            "status_code": response.status_code,
        }

    except requests.RequestException as e:

        print("=" * 60)
        print("ADMIN DELETE USER REQUEST ERROR")
        print(e)
        print("=" * 60)

        return {
            "success": False,
            "error": f"Backend connection error: {str(e)}",
        }
    

def get_admin_vehicles(
    token,
    search="",
    status="",
    page=1,
    limit=10,
):

    if not token:
        return {
            "success": False,
            "error": "Authentication token is missing.",
            "status_code": 401,
        }

    try:

        response = requests.get(
            f"{FASTAPI_URL}/admin/vehicles/",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
            params={
                "search": search,
                "status": status,
                "page": page,
                "limit": limit,
            },
            timeout=15,
        )

    except requests.RequestException as e:

        print("=" * 70)
        print("ADMIN VEHICLES API CONNECTION ERROR")
        print(e)
        print("=" * 70)

        return {
            "success": False,
            "error": "Unable to connect to the backend server.",
            "status_code": None,
        }

    # ==================================================
    # SUCCESS
    # ==================================================

    if response.status_code == 200:

        try:
            data = response.json()
        except ValueError:

            return {
                "success": False,
                "error": "Backend returned an invalid response.",
                "status_code": 200,
            }

        return {
            "success": True,
            "data": data,
            "status_code": 200,
        }

    # ==================================================
    # TOKEN EXPIRED / UNAUTHORIZED
    # ==================================================

    if response.status_code == 401:

        try:

            detail = response.json().get(
                "detail",
                "Authentication token has expired."
            )

        except Exception:

            detail = (
                "Authentication token has expired."
            )

        print("=" * 70)
        print("ADMIN VEHICLES API - 401")
        print("DETAIL:", detail)
        print("=" * 70)

        return {
            "success": False,
            "error": detail,
            "status_code": 401,
        }

    # ==================================================
    # OTHER API ERROR
    # ==================================================

    try:

        error = response.json().get(
            "detail",
            "Unable to load vehicles."
        )

    except Exception:

        error = (
            f"Unable to load vehicles. "
            f"HTTP {response.status_code}"
        )

    print("=" * 70)
    print("ADMIN VEHICLES API ERROR")
    print("STATUS:", response.status_code)
    print("ERROR:", error)
    print("=" * 70)

    return {
        "success": False,
        "error": error,
        "status_code": response.status_code,
    }


def get_admin_vehicle_details(
    token,
    vehicle_id
):
    try:
        response = requests.get(
            f"{FASTAPI_URL}/admin/vehicles/{vehicle_id}",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("=" * 60)
        print("ADMIN VEHICLE DETAILS")
        print("VEHICLE ID:", vehicle_id)
        print("URL:", f"{FASTAPI_URL}/admin/vehicles/{vehicle_id}")
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json(),
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to load vehicle details."
            )
        except Exception:
            error = response.text

        return {
            "success": False,
            "error": error,
            "status_code": response.status_code,
        }

    except requests.RequestException as e:

        print(
            "ADMIN VEHICLE DETAILS ERROR:",
            e
        )

        return {
            "success": False,
            "error": str(e),
        }

def delete_admin_vehicle_api(
    token,
    vehicle_id
):
    try:

        url = (
            f"{FASTAPI_URL}"
            f"/admin/vehicles/"
            f"{vehicle_id}"
        )

        response = requests.delete(
            url,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("=" * 60)
        print("ADMIN DELETE VEHICLE")
        print("VEHICLE ID:", vehicle_id)
        print("URL:", url)
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code in [200, 204]:

            return {
                "success": True,
                "data": (
                    response.json()
                    if response.content
                    else {}
                ),
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to delete vehicle."
            )

        except Exception:

            error = response.text

        return {
            "success": False,
            "error": error,
            "status_code": response.status_code,
        }

    except requests.RequestException as e:

        print(
            "ADMIN DELETE VEHICLE ERROR:",
            e
        )

        return {
            "success": False,
            "error": str(e),
        }

# ==========================================
# ADMIN BOOKINGS
# ==========================================

def get_admin_bookings(token):

    response = requests.get(
        f"{FASTAPI_URL}/admin/bookings/",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json()
        }

    return {
        "success": False,
        "error": response.text
    }


def get_admin_booking_details(
    token,
    booking_id
):

    response = requests.get(
        f"{FASTAPI_URL}/admin/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json()
        }

    return {
        "success": False,
        "error": response.text
    }


def search_admin_bookings(
    token,
    status=None,
    payment_status=None
):

    params = {}

    if status:
        params["status"] = status

    if payment_status:
        params["payment_status"] = payment_status

    response = requests.get(
        f"{FASTAPI_URL}/admin/bookings/search",
        headers={
            "Authorization": f"Bearer {token}"
        },
        params=params
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json()
        }

    return {
        "success": False,
        "error": response.text
    }


def update_admin_booking_status(
    token,
    booking_id,
    status
):

    response = requests.put(
        f"{FASTAPI_URL}/admin/bookings/{booking_id}/status",
        headers={
            "Authorization": f"Bearer {token}"
        },
        params={
            "status": status
        }
    )

    if response.status_code == 200:
        return {
            "success": True
        }

    return {
        "success": False,
        "error": response.text
    }


def delete_admin_booking(
    token,
    booking_id
):

    response = requests.delete(
        f"{FASTAPI_URL}/admin/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True
        }

    return {
        "success": False,
        "error": response.text
    }


# ==========================================
# ADMIN PAYMENTS
# ==========================================

def get_admin_payments(token):

    response = requests.get(
        f"{FASTAPI_URL}/admin/payments/",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json()
        }

    return {
        "success": False,
        "error": response.text
    }


def get_admin_payment_details(
    token,
    payment_id
):

    response = requests.get(
        f"{FASTAPI_URL}/admin/payments/{payment_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json()
        }

    return {
        "success": False,
        "error": response.text
    }


def search_admin_payments(
    token,
    payment_status=None,
    payment_method=None
):

    params = {}

    if payment_status:
        params["payment_status"] = payment_status

    if payment_method:
        params["payment_method"] = payment_method

    response = requests.get(
        f"{FASTAPI_URL}/admin/payments/search",
        headers={
            "Authorization": f"Bearer {token}"
        },
        params=params
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json()
        }

    return {
        "success": False,
        "error": response.text
    }


def approve_admin_refund(
    token,
    payment_id
):

    response = requests.put(
        f"{FASTAPI_URL}/admin/payments/{payment_id}/approve-refund",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True
        }

    return {
        "success": False,
        "error": response.text
    }


def delete_admin_payment(
    token,
    payment_id
):

    response = requests.delete(
        f"{FASTAPI_URL}/admin/payments/{payment_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return {
            "success": True
        }

    return {
        "success": False,
        "error": response.text
    }


# ==========================================
# ADMIN ANALYTICS
# ==========================================

def get_admin_dashboard(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/admin/analytics/dashboard",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:

            error = response.json().get(
                "detail",
                "Unable to load analytics."
            )

        except Exception:

            error = "Unable to load analytics."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": str(e)
        }
    

# ============================================================
# GET ALL NOTIFICATIONS
# ============================================================

def get_notifications(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/notifications/my",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        if response.status_code == 200:

            data = response.json()

            if isinstance(data, list):
                return data

            return data.get(
                "notifications",
                []
            )

        print("=" * 60)
        print("GET NOTIFICATIONS ERROR")
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        return []

    except requests.RequestException as e:

        print("GET NOTIFICATIONS REQUEST ERROR:", e)

        return []


# ============================================================
# GET UNREAD COUNT
# ============================================================

def unread_notifications(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/notifications/unread-count",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        if response.status_code == 200:

            return response.json()

        print("=" * 60)
        print("UNREAD COUNT ERROR")
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        return {
            "unread": 0
        }

    except requests.RequestException as e:

        print("UNREAD COUNT REQUEST ERROR:", e)

        return {
            "unread": 0
        }


# ============================================================
# MARK ONE NOTIFICATION AS READ
# ============================================================

def mark_notification_read(
    token,
    notification_id
):

    try:

        url = (
            f"{FASTAPI_URL}"
            f"/notifications/"
            f"{notification_id}"
            f"/read"
        )

        response = requests.put(
            url,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("=" * 60)
        print("MARK NOTIFICATION READ")
        print("URL:", url)
        print("NOTIFICATION ID:", notification_id)
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to mark notification as read."
            )
        except Exception:
            error = "Unable to mark notification as read."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("MARK READ REQUEST ERROR:", e)

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# MARK ALL NOTIFICATIONS AS READ
# ============================================================

def mark_all_notifications(token):

    try:

        url = (
            f"{FASTAPI_URL}"
            f"/notifications/read-all"
        )

        response = requests.put(
            url,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("=" * 60)
        print("MARK ALL NOTIFICATIONS READ")
        print("URL:", url)
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json()
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to mark notifications as read."
            )
        except Exception:
            error = "Unable to mark notifications as read."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("MARK ALL READ REQUEST ERROR:", e)

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# DELETE NOTIFICATION
# ============================================================

def delete_notification(
    token,
    notification_id
):

    try:

        url = (
            f"{FASTAPI_URL}"
            f"/notifications/"
            f"{notification_id}"
        )

        response = requests.delete(
            url,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("=" * 60)
        print("DELETE NOTIFICATION")
        print("URL:", url)
        print("NOTIFICATION ID:", notification_id)
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        if response.status_code in [200, 204]:

            return {
                "success": True,
                "data": (
                    response.json()
                    if response.content
                    else {}
                )
            }

        try:
            error = response.json().get(
                "detail",
                "Unable to delete notification."
            )
        except Exception:
            error = "Unable to delete notification."

        return {
            "success": False,
            "error": error
        }

    except requests.RequestException as e:

        print("DELETE NOTIFICATION REQUEST ERROR:", e)

        return {
            "success": False,
            "error": str(e)
        }

# ==========================================
# CUSTOMER DOCUMENTS
# ==========================================

def upload_documents(
    token,
    aadhaar,
    driving_license
):

    files = {
        "aadhaar": (
            aadhaar.name,
            aadhaar.read(),
            aadhaar.content_type,
        ),
        "driving_license": (
            driving_license.name,
            driving_license.read(),
            driving_license.content_type,
        ),
    }

    response = requests.post(
        f"{FASTAPI_URL}/documents/upload",
        headers={
            "Authorization": f"Bearer {token}"
        },
        files=files,
    )

    if response.status_code == 200:
        return response.json()

    return {
        "success": False,
        "detail": response.text,
    }


def get_my_documents(token):

    response = requests.get(
        f"{FASTAPI_URL}/documents/my",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    if response.status_code == 200:

        result = response.json()

        return {
            "success": True,
            "data": result["data"]
        }

    return {
        "success": False,
        "detail": response.text
    }


def get_all_documents(token):

    response = requests.get(
        f"{FASTAPI_URL}/documents/all",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json(),
        }

    return {
        "success": False,
        "detail": response.text,
    }


def approve_document(
    token,
    user_id
):

    response = requests.put(
        f"{FASTAPI_URL}/documents/{user_id}/approve",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    if response.status_code == 200:
        return response.json()

    return {
        "success": False,
        "detail": response.text,
    }


def reject_document(
    token,
    user_id
):

    response = requests.put(
        f"{FASTAPI_URL}/documents/{user_id}/reject",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    if response.status_code == 200:
        return response.json()

    return {
        "success": False,
        "detail": response.text,
    }



def get_customer_documents(token, user_id):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/documents/user/{user_id}",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        print("=" * 60)
        print("CUSTOMER DOCUMENT API")
        print("USER ID:", user_id)
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 60)

        # --------------------------------------------------
        # FastAPI returned success
        # --------------------------------------------------

        if response.status_code == 200:

            data = response.json()

            documents = data.get("data")

            if not documents:

                return {
                    "success": False,
                    "data": None,
                    "error": "Customer has not uploaded documents."
                }

            return {
                "success": True,
                "data": documents,
                "error": None,
            }

        # --------------------------------------------------
        # Customer documents not found
        # --------------------------------------------------

        if response.status_code == 404:

            return {
                "success": False,
                "data": None,
                "error": "Customer has not uploaded documents."
            }

        # --------------------------------------------------
        # Forbidden
        # --------------------------------------------------

        if response.status_code == 403:

            return {
                "success": False,
                "data": None,
                "error": "You are not authorized to view these documents."
            }

        # --------------------------------------------------
        # Other API errors
        # --------------------------------------------------

        try:
            error_data = response.json()

            error_message = (
                error_data.get("detail")
                or error_data.get("message")
                or "Unable to retrieve customer documents."
            )

        except ValueError:

            error_message = (
                "Unable to retrieve customer documents."
            )

        return {
            "success": False,
            "data": None,
            "error": error_message,
        }

    # ------------------------------------------------------
    # Connection / requests error
    # ------------------------------------------------------

    except requests.RequestException as e:

        print("CUSTOMER DOCUMENT REQUEST ERROR:", str(e))

        return {
            "success": False,
            "data": None,
            "error": "Unable to connect to the document service."
        }

    # ------------------------------------------------------
    # Unexpected error
    # ------------------------------------------------------

    except Exception as e:

        print("CUSTOMER DOCUMENT UNEXPECTED ERROR:", str(e))

        return {
            "success": False,
            "data": None,
            "error": "Something went wrong while loading customer documents."
        }
    
    
def get_booking_documents(token, booking_id):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/documents/booking/{booking_id}",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10
        )

        print("BOOKING DOCUMENT STATUS:", response.status_code)
        print("BOOKING DOCUMENT RESPONSE:", response.text)

        if response.status_code == 200:

            result = response.json()

            return {
                "success": True,
                "data": result["data"]
            }

        return {
            "success": False,
            "data": None,
            "error": response.text
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "data": None,
            "error": str(e)
        }
    
def verify_customer_documents(token, user_id):
    """
    Verify customer documents using the FastAPI owner endpoint.
    FastAPI endpoint:
        PUT /documents/verify/{user_id}
    """

    try:
        url = f"{FASTAPI_URL}/documents/verify/{user_id}"

        print("=" * 70)
        print("VERIFY CUSTOMER DOCUMENTS API")
        print("URL:", url)
        print("METHOD: PUT")
        print("USER ID:", user_id)
        print("=" * 70)

        response = requests.put(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
            timeout=10,
        )

        print("VERIFY STATUS:", response.status_code)
        print("VERIFY RESPONSE:", response.text)
        print("=" * 70)

        # -----------------------------------------
        # SUCCESS
        # -----------------------------------------

        if response.status_code == 200:

            try:
                data = response.json()
            except ValueError:
                data = {}

            return {
                "success": True,
                "data": data.get("data"),
                "message": data.get(
                    "message",
                    "Documents verified successfully."
                ),
            }

        # -----------------------------------------
        # FASTAPI ERROR
        # -----------------------------------------

        try:
            error_data = response.json()
        except ValueError:
            error_data = {}

        return {
            "success": False,
            "error": error_data.get(
                "detail",
                response.text
            ),
            "status_code": response.status_code,
        }

    except requests.RequestException as e:

        print("=" * 70)
        print("VERIFY DOCUMENT REQUEST ERROR")
        print(str(e))
        print("=" * 70)

        return {
            "success": False,
            "error": str(e),
        }


def update_documents(
    token,
    aadhaar=None,
    driving_license=None
):

    files = {}

    if aadhaar:

        files["aadhaar"] = (
            aadhaar.name,
            aadhaar.read(),
            aadhaar.content_type,
        )

    if driving_license:

        files["driving_license"] = (
            driving_license.name,
            driving_license.read(),
            driving_license.content_type,
        )

    response = requests.put(
        f"{FASTAPI_URL}/documents/update",
        headers={
            "Authorization": f"Bearer {token}"
        },
        files=files,
    )

    if response.status_code == 200:
        return response.json()

    return {
        "success": False,
        "detail": response.text,
    }


def delete_documents(token):

    response = requests.delete(
        f"{FASTAPI_URL}/documents/delete",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    if response.status_code == 200:
        return response.json()

    return {
        "success": False,
        "detail": response.text,
    }


# ==========================================
# CHANGE LOCATION
# ==========================================

def change_location_api(
    token,
    city
):

    response = requests.put(
        f"{FASTAPI_URL}/users/location",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "city": city
        },
    )

    if response.status_code == 200:
        return {
            "success": True,
            "data": response.json(),
        }

    return {
        "success": False,
        "detail": response.text,
    }


# ==========================================
# OWNER PROFILE
# ==========================================

def get_owner_garage(owner_id):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/owners/garage/{owner_id}"
        )

        if response.status_code == 200:
            return response.json()

        return {
            "success": False,
            "error": response.text
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": str(e)
        }

def get_owner_vehicles(owner_id):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/owners/{owner_id}/vehicles",
            timeout=10
        )

        if response.status_code == 200:

            result = response.json()

            return {
                "success": True,
                "data": result.get("data", [])
            }

        return {
            "success": False,
            "data": [],
            "error": response.text
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "data": [],
            "error": str(e)
        }
    
def get_owners_by_city(city):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/owners/{city}",
            timeout=10
        )

        print("URL:", response.url)
        print("STATUS:", response.status_code)
        print("BODY:", response.text)

        if response.status_code == 200:

            data = response.json()

            return {
                "success": data.get("success", False),
                "data": data.get("data", [])
            }

        return {
            "success": False,
            "data": [],
            "error": response.text
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "data": [],
            "error": str(e)
        }

    
def update_owner_profile(
    token,
    post_data,
    file_data,
):
    """
    Send owner profile update to FastAPI.
    """

    # ==========================================================
    # FILES
    # ==========================================================

    files = {}

    profile_image = file_data.get(
        "profile_image"
    )

    cover_image = file_data.get(
        "cover_image"
    )

    if profile_image:

        files["profile_image"] = (
            profile_image.name,
            profile_image.read(),
            profile_image.content_type,
        )

    if cover_image:

        files["cover_image"] = (
            cover_image.name,
            cover_image.read(),
            cover_image.content_type,
        )

    # ==========================================================
    # FORM DATA
    # ==========================================================

    data = {
        "full_name": post_data.get(
            "full_name",
            ""
        ),

        "phone": post_data.get(
            "phone",
            ""
        ),

        "city": post_data.get(
            "city",
            ""
        ),

        "about": post_data.get(
            "about",
            ""
        ),
    }

    # ==========================================================
    # FASTAPI REQUEST
    # ==========================================================

    try:

        response = requests.put(
            f"{FASTAPI_URL}/auth/profile",

            headers={
                "Authorization": f"Bearer {token}"
            },

            data=data,

            files=files,

            timeout=30,
        )

        print("=" * 70)
        print("OWNER PROFILE UPDATE API")
        print("STATUS:", response.status_code)
        print("RESPONSE:", response.text)
        print("=" * 70)

        # ======================================================
        # SUCCESS
        # ======================================================

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json(),
            }

        # ======================================================
        # ERROR
        # ======================================================

        try:

            error = response.json().get(
                "detail",
                "Unable to update profile."
            )

        except Exception:

            error = response.text

        return {
            "success": False,
            "error": error,
        }

    except requests.RequestException as e:

        print(
            "OWNER PROFILE CONNECTION ERROR:",
            e
        )

        return {
            "success": False,
            "error": "Unable to connect to FastAPI server."
        }
    

def update_admin_vehicle_api(token, vehicle_id, data):
    try:
        response = requests.put(
            f"{FASTAPI_URL}/admin/vehicles/{vehicle_id}",
            headers={
                "Authorization": f"Bearer {token}"
            },
            json=data,
            timeout=15,
        )

        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "error": response.text
        }

    except requests.RequestException as e:
        return {
            "success": False,
            "error": str(e)
        }


def search_vehicles(location):
    try:
        response = requests.get(
            f"{FASTAPI_URL}/vehicles/search",
            params={"location": location}
        )

        response.raise_for_status()

        return response.json()

    except Exception as e:
        print("SEARCH ERROR:", e)
        return []