import requests
from .admin_required import admin_required
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from urllib.parse import urlencode
from .auth_helper import get_logged_in_user
from .tab_auth import (
    create_tab_session,
    save_tab_session,
    get_tab_session,
    delete_tab_session,
    require_tab_session,
)
from .api import (
    get_all_vehicles,
    get_vehicle,
    create_booking,
    login_user,
    register_user,
    get_current_user,
    get_customer_dashboard,
    get_owner_dashboard, 
    get_my_bookings,
    get_owner_bookings,
    verify_customer_documents,
    accept_booking_api,
    reject_booking_api,
    pay_booking_api,
    create_vehicle,
    upload_vehicle_images,
    get_my_vehicles,
    update_vehicle_api,
    delete_vehicle_api,
    delete_vehicle_image_api,
    get_my_payments_api,
    get_owner_payments,
    get_payment_details_api,
    create_review,
    get_my_reviews,
    update_review_api,
    delete_review_api,
    get_vehicle_reviews,
    get_admin_users,
    delete_admin_user_api,
    get_user_details,
    get_admin_vehicles,
    get_admin_vehicle_details,
    delete_admin_vehicle_api,
    get_admin_bookings,
    get_admin_booking_details,
    update_admin_booking_status,
    delete_admin_booking,
    get_admin_payments,
    get_admin_payment_details,
    approve_admin_refund,
    delete_admin_payment,
    get_admin_dashboard,
    get_notifications,
    unread_notifications,
    mark_notification_read,
    mark_all_notifications,
    delete_notification,
    upload_documents,
    get_my_documents,
    delete_documents,
    update_documents,
    get_owners_by_city,
    update_owner_profile,
    get_owner_garage,
    search_vehicles,
    get_customer_documents,
    cancel_booking_api,
    
)


FASTAPI_URL = "http://127.0.0.1:8000"

def sid_redirect(view_name, sid=None, *args, **kwargs):
    """
    Redirect to a Django URL while preserving the tab SID.
    """

    if not sid:
        sid = create_tab_session()

    url = reverse(
        view_name,
        args=args,
        kwargs=kwargs,
    )

    query_string = urlencode({
        "sid": sid,
    })

    return redirect(
        f"{url}?{query_string}"
    )

def home(request):

    print("\n\n")
    print("############################################")
    print("########### HOME VIEW IS RUNNING ###########")
    print("############################################")

    tab_session, sid = require_tab_session(request)

    print("SID =", sid)
    print("TAB SESSION =", tab_session)

    if not tab_session:
        if not sid:
            sid = create_tab_session()

        return sid_redirect("login", sid)

    city = tab_session.get("city")

    print("SELECTED CITY =", city)

    owners = []

    if city:
        result = get_owners_by_city(city)

        print("OWNER API RESULT =", result)

        if result.get("success"):
            owners = result.get("data", [])

    print("OWNERS =", owners)

    return render(
        request,
        "home.html",
        {
            "owners": owners,
            "selected_city": city,
            "sid": sid,
        }
    )


def login(request):

    sid = (
        request.GET.get("sid")
        or request.POST.get("sid")
    )

    if not sid:

        sid = create_tab_session()

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # ALREADY LOGGED IN IN THIS TAB
    # ========================================================

    tab_session = get_tab_session(sid)

    if tab_session:

        role = tab_session.get("role")

        if role == "customer":
            return redirect(
                f"/customer/dashboard/?sid={sid}"
            )

        elif role == "owner":
            return redirect(
                f"/owner/dashboard/?sid={sid}"
            )

        elif role == "admin":
            return redirect(
                f"/admin/dashboard/?sid={sid}"
            )

    # ========================================================
    # LOGIN FORM SUBMITTED
    # ========================================================

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        result = login_user(
            email,
            password
        )

        print("=" * 60)
        print("LOGIN RESULT:")
        print(result)
        print("=" * 60)

        if not result.get("success"):

            return render(
                request,
                "login.html",
                {
                    "error": result.get(
                        "error",
                        "Invalid email or password."
                    ),
                    "sid": sid,
                },
            )

        # ====================================================
        # GET JWT
        # ====================================================

        token = result["data"]["access_token"]

        # ====================================================
        # GET CURRENT USER
        # ====================================================

        user_result = get_current_user(token)

        print("=" * 60)
        print("USER RESULT:")
        print(user_result)
        print("=" * 60)

        if not user_result.get("success"):

            return render(
                request,
                "login.html",
                {
                    "error": user_result.get(
                        "error",
                        "Unable to load user information."
                    ),
                    "sid": sid,
                },
            )

        user = user_result["data"]

        role = str(
            user["role"]
        ).strip().lower()

        # ====================================================
        # SAVE LOGIN FOR THIS TAB ONLY
        # ====================================================

        save_tab_session(
            sid,
            token,
            user,
        )

        print("=" * 60)
        print("TAB LOGIN CREATED")
        print("SID:", sid)
        print("USER:", user.get("email"))
        print("ROLE:", role)
        print("=" * 60)

        # ====================================================
        # REDIRECT
        # ====================================================

        if role == "customer":

            return redirect(
                f"/customer/dashboard/?sid={sid}"
            )

        elif role == "owner":

            return redirect(
                f"/owner/dashboard/?sid={sid}"
            )

        elif role == "admin":

            return redirect(
                f"/admin/dashboard/?sid={sid}"
            )

        return render(
            request,
            "login.html",
            {
                "error": "Invalid user role.",
                "sid": sid,
            },
        )

    # ========================================================
    # LOGIN PAGE
    # ========================================================

    return render(
        request,
        "login.html",
        {
            "sid": sid,
        }
    )

def logout(request):

    sid = (
        request.GET.get("sid")
        or request.POST.get("sid")
    )

    if sid:
        delete_tab_session(sid)

    if not sid:
        sid = create_tab_session()

    return redirect(
        f"/login/?sid={sid}"
    )

def register(request):

    # ========================================================
    # GET TAB SESSION ID
    # ========================================================

    sid = (
        request.GET.get("sid")
        or request.POST.get("sid")
    )

    if not sid:

        sid = create_tab_session()

        return redirect(
            f"/register/?sid={sid}"
        )

    # ========================================================
    # REGISTER
    # ========================================================

    if request.method == "POST":

        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        city = request.POST.get("city")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")

        # ====================================================
        # PASSWORD CHECK
        # ====================================================

        if password != confirm_password:

            return render(
                request,
                "register.html",
                {
                    "error": "Passwords do not match.",
                    "sid": sid,
                }
            )

        # ====================================================
        # API REGISTER
        # ====================================================

        response = register_user(
            full_name,
            email,
            phone,
            city,
            password,
            role,
        )

        # ====================================================
        # SUCCESS
        # ====================================================

        if response["success"]:

            return redirect(
                f"/login/?sid={sid}"
            )

        # ====================================================
        # ERROR
        # ====================================================

        return render(
            request,
            "register.html",
            {
                "error": response["error"],
                "sid": sid,
            }
        )

    # ========================================================
    # REGISTER PAGE
    # ========================================================

    return render(
        request,
        "register.html",
        {
            "sid": sid,
        }
    )


def customer_dashboard(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid or create_tab_session()}"
        )

    token = tab_session["access_token"]

    user = {
        "id": tab_session["user_id"],
        "full_name": tab_session["full_name"],
        "email": tab_session["email"],
        "role": tab_session["role"],
    }

    if user["role"].lower() != "customer":
        return redirect(
            f"/?sid={sid}"
        )

    booking_result = get_my_bookings(token)

    print("CUSTOMER BOOKING API RESULT:", booking_result)

    if (
        isinstance(booking_result, dict)
        and booking_result.get("success")
    ):
        bookings = booking_result.get("data", [])

    elif isinstance(booking_result, list):
        bookings = booking_result

    else:
        bookings = []

    print("CUSTOMER BOOKINGS:", bookings)

    total_bookings = len(bookings)

    pending_bookings = 0
    accepted_bookings = 0
    cancelled_bookings = 0
    completed_bookings = 0

    for booking in bookings:

        status = str(
            booking.get("status", "")
        ).strip().lower()

        if status == "pending":

            pending_bookings += 1

        elif status in [
            "accepted",
            "confirmed"
        ]:

            accepted_bookings += 1

        elif status in [
            "cancelled",
            "canceled"
        ]:

            cancelled_bookings += 1

        elif status == "completed":

            completed_bookings += 1

    full_name = user.get(
        "full_name",
        "Customer"
    )

    print(
        "CUSTOMER DASHBOARD:",
        {
            "total": total_bookings,
            "pending": pending_bookings,
            "accepted": accepted_bookings,
            "cancelled": cancelled_bookings,
            "completed": completed_bookings,
        }
    )

    context = {

        "full_name": full_name,

        "dashboard": {

            "total_bookings": total_bookings,

            "pending": pending_bookings,

            "accepted": accepted_bookings,

            "cancelled": cancelled_bookings,

            "completed": completed_bookings,

        },

        "bookings": bookings,

    }

    return render(
        request,
        "customer/dashboard.html",
        context
    )


def owner_dashboard(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid or create_tab_session()}"
        )

    token = tab_session["access_token"]
    role = tab_session["role"]

    if role != "owner":
        return redirect(
            f"/?sid={sid}"
        )

    # REST OF YOUR EXISTING CODE
    vehicle_result = get_my_vehicles(token)

    if (
        isinstance(vehicle_result, dict)
        and vehicle_result.get("success")
    ):
        vehicles = vehicle_result.get("data", [])
    else:
        vehicles = []

    total_vehicles = len(vehicles)

    booking_result = get_owner_bookings(token)

    if (
        isinstance(booking_result, dict)
        and booking_result.get("success")
    ):
        bookings = booking_result.get("data", [])
    else:
        bookings = []

    total_bookings = len(bookings)

    pending_bookings = 0
    accepted_bookings = 0
    cancelled_bookings = 0
    completed_bookings = 0

    total_revenue = 0

    for booking in bookings:

        booking_status = str(
            booking.get("status", "")
        ).lower()

        payment_status = str(
            booking.get("payment_status", "")
        ).lower()

        if booking_status == "pending":

            pending_bookings += 1

        elif booking_status in [
            "accepted",
            "confirmed"
        ]:

            accepted_bookings += 1

        elif booking_status in [
            "cancelled",
            "canceled"
        ]:

            cancelled_bookings += 1

        elif booking_status == "completed":

            completed_bookings += 1

        if payment_status == "paid":

            try:

                total_revenue += float(
                    booking.get(
                        "total_price",
                        0
                    )
                )

            except (ValueError, TypeError):

                pass

    print("OWNER VEHICLES:", vehicles)
    print("OWNER BOOKINGS:", bookings)

    print(
        "OWNER DASHBOARD:",
        {
            "vehicles": total_vehicles,
            "bookings": total_bookings,
            "pending": pending_bookings,
            "accepted": accepted_bookings,
            "completed": completed_bookings,
            "cancelled": cancelled_bookings,
            "revenue": total_revenue,
        }
    )

    context = {

        "total_vehicles": total_vehicles,

        "total_bookings": total_bookings,

        "pending_bookings": pending_bookings,

        "accepted_bookings": accepted_bookings,

        "completed_bookings": completed_bookings,

        "cancelled_bookings": cancelled_bookings,

        "total_revenue": total_revenue,

        "sid": sid,

    }

    return render(
            request,
            "owner/dashboard.html",
            context
        )


@admin_required
def admin_dashboard(request):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    # ========================================================
    # NOT LOGGED IN
    # ========================================================

    if not tab_session:
        if not sid:
            sid = create_tab_session()

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET USER INFORMATION
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # CHECK TOKEN
    # ========================================================

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # CHECK ADMIN ROLE
    # ========================================================

    if role != "admin":
        return redirect(
            f"/?sid={sid}"
        )

    # ========================================================
    # FASTAPI REQUEST
    # ========================================================

    headers = {
        "Authorization": f"Bearer {token}"
    }

    try:

        response = requests.get(
            f"{FASTAPI_URL}/admin/analytics/dashboard",
            headers=headers,
            timeout=10,
        )

        # ====================================================
        # TOKEN EXPIRED / UNAUTHORIZED
        # ====================================================

        if response.status_code == 401:

            return redirect(
                f"/login/?sid={sid}"
            )

        # ====================================================
        # OTHER API ERROR
        # ====================================================

        if response.status_code != 200:

            messages.error(
                request,
                "Unable to load admin dashboard."
            )

            return render(
                request,
                "dashboard/dashboard.html",
                {
                    "stats": {
                        "customers": 0,
                        "owners": 0,
                        "vehicles": 0,
                        "pending_vehicles": 0,
                        "bookings": 0,
                        "pending_bookings": 0,
                        "reviews": 0,
                        "revenue": 0,
                    },
                    "sid": sid,
                }
            )

        # ====================================================
        # GET API DATA
        # ====================================================

        data = response.json()

        # ====================================================
        # CREATE DASHBOARD STATS
        # ====================================================

        stats = {
            "customers": data["users"]["customers"],
            "owners": data["users"]["owners"],
            "vehicles": data["vehicles"]["total"],
            "pending_vehicles": data["vehicles"]["unavailable"],
            "bookings": data["bookings"]["total"],
            "pending_bookings": data["bookings"]["pending"],
            "reviews": 0,
            "revenue": data["payments"]["revenue"],
        }

        # ====================================================
        # RENDER ADMIN DASHBOARD
        # ====================================================

        return render(
            request,
            "dashboard/dashboard.html",
            {
                "stats": stats,
                "sid": sid,
            }
        )

    except requests.RequestException as e:

        print("=" * 60)
        print("ADMIN DASHBOARD API ERROR:")
        print(e)
        print("=" * 60)

        messages.error(
            request,
            "Unable to connect to FastAPI server."
        )

        return render(
            request,
            "dashboard/dashboard.html",
            {
                "stats": {
                    "customers": 0,
                    "owners": 0,
                    "vehicles": 0,
                    "pending_vehicles": 0,
                    "bookings": 0,
                    "pending_bookings": 0,
                    "reviews": 0,
                    "revenue": 0,
                },
                "sid": sid,
            }
        )

    except (KeyError, TypeError, ValueError) as e:

        print("=" * 60)
        print("ADMIN DASHBOARD DATA ERROR:")
        print(e)
        print("=" * 60)

        messages.error(
            request,
            "Invalid dashboard data received from server."
        )

        return render(
            request,
            "dashboard/dashboard.html",
            {
                "stats": {
                    "customers": 0,
                    "owners": 0,
                    "vehicles": 0,
                    "pending_vehicles": 0,
                    "bookings": 0,
                    "pending_bookings": 0,
                    "reviews": 0,
                    "revenue": 0,
                },
                "sid": sid,
            }
        )

    

@admin_required
def admin_users(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")

    if not token:
        return redirect(f"/login/?sid={sid}")

    search = request.GET.get("search", "")
    role = request.GET.get("role", "")
    status = request.GET.get("status", "")

    page = int(request.GET.get("page", 1))

    result = get_admin_users(
        token=token,
        search=search,
        role=role,
        status=status,
        page=page,
    )

    if not result["success"]:
        return render(
            request,
            "dashboard/users.html",
            {
                "users": [],
                "error": result["error"],
                "current_page": 1,
                "total_pages": 1,
                "search": search,
                "selected_role": role,
                "selected_status": status,
                "total_users": 0,
                "customers": 0,
                "owners": 0,
                "admins": 0,
            },
        )

    response = result["data"]

    users = response.get("users", [])

    current_page = response.get("page", 1)
    total_pages = response.get("total_pages", 1)
    total_users = response.get("total", len(users))

    total_admins = sum(
        1
        for user in users
        if str(user.get("role", "")).strip().lower() == "admin"
    )

    total_customers = sum(
        1
        for user in users
        if str(user.get("role", "")).strip().lower() == "customer"
    )

    total_owners = sum(
        1
        for user in users
        if str(user.get("role", "")).strip().lower() == "owner"
    )

    context = {
        "users": users,
        "total_users": total_users,
        "customers": total_customers,
        "owners": total_owners,
        "admins": total_admins,
        "search": search,
        "selected_role": role,
        "selected_status": status,
        "current_page": current_page,
        "total_pages": total_pages,
        "sid":sid,
    }

    return render(
        request,
        "dashboard/users.html",
        context,
    )


@admin_required
def delete_admin_user(request, user_id):

    # ========================================================
    # ONLY POST ALLOWED
    # ========================================================

    if request.method != "POST":

        sid = request.GET.get(
            "sid",
            ""
        )

        return redirect(
            f"/admin/users/?sid={sid}"
        )

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # ADMIN CHECK
    # ========================================================

    if tab_session.get("role") != "admin":

        return redirect(
            f"/home/?sid={sid}"
        )

    # ========================================================
    # DELETE USER
    # ========================================================

    result = delete_admin_user_api(
        token=token,
        user_id=user_id,
    )

    # ========================================================
    # API SUCCESS
    # ========================================================

    if result.get("success"):

        messages.success(
            request,
            "User deleted successfully."
        )

    # ========================================================
    # API FAILED
    # ========================================================

    else:

        error = result.get(
            "error",
            "Unable to delete user."
        )

        print("=" * 60)
        print("ADMIN DELETE USER FAILED")
        print("USER ID:", user_id)
        print("ERROR:", error)
        print("=" * 60)

        messages.error(
            request,
            error
        )

    # ========================================================
    # BACK TO USER MANAGEMENT
    # ========================================================

    return redirect(
        f"/admin/users/?sid={sid}"
    )


@admin_required
def admin_user_details(request, user_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # ADMIN CHECK
    # ========================================================

    if tab_session.get("role") != "admin":

        return redirect(
            f"/home/?sid={sid}"
        )

    # ========================================================
    # GET USER DETAILS
    # ========================================================

    result = get_user_details(
        token=token,
        user_id=user_id,
    )

    # ========================================================
    # API ERROR
    # ========================================================

    if not result.get("success"):

        error = result.get(
            "error",
            "Unable to load user details."
        )

        print("=" * 60)
        print("ADMIN USER DETAILS FAILED")
        print("USER ID:", user_id)
        print("ERROR:", error)
        print("=" * 60)

        messages.error(
            request,
            error
        )

        return redirect(
            f"/admin/users/?sid={sid}"
        )

    # ========================================================
    # USER DATA
    # ========================================================

    user = result.get(
        "data",
        {}
    )

    # ========================================================
    # RENDER
    # ========================================================

    return render(
        request,
        "dashboard/user_details.html",
        {
            "user": user,
            "sid": sid,
        },
    )
# ======================================================
# ADMIN VEHICLE MANAGEMENT
# ======================================================


@admin_required
def admin_vehicles(request):

    # ==================================================
    # GET TAB SESSION
    # ==================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ==================================================
    # GET ACCESS TOKEN
    # ==================================================

    token = tab_session.get(
        "access_token"
    )

    if not token:

        delete_tab_session(sid)

        return redirect(
            f"/login/?sid={sid}"
        )

    # ==================================================
    # CHECK ROLE
    # ==================================================

    role = str(
        tab_session.get(
            "role",
            ""
        )
    ).strip().lower()

    if role != "admin":

        return sid_redirect(
            "home",
            sid,
        )

    # ==================================================
    # FILTERS
    # ==================================================

    search = request.GET.get(
        "search",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        ""
    ).strip()

    # ==================================================
    # PAGE
    # ==================================================

    try:

        page = int(
            request.GET.get(
                "page",
                1
            )
        )

    except (
        ValueError,
        TypeError
    ):

        page = 1

    if page < 1:
        page = 1

    # ==================================================
    # CALL FASTAPI
    # ==================================================

    result = get_admin_vehicles(
        token=token,
        search=search,
        status=status,
        page=page,
        limit=10,
    )

    # ==================================================
    # TOKEN EXPIRED
    # ==================================================

    if result.get(
        "status_code"
    ) == 401:

        print("=" * 70)
        print("ADMIN VEHICLES")
        print("TOKEN EXPIRED")
        print("SID:", sid)
        print("=" * 70)

        delete_tab_session(sid)

        return redirect(
            f"/login/?sid={sid}"
        )

    # ==================================================
    # API ERROR
    # ==================================================

    if not result.get(
        "success"
    ):

        return render(
            request,
            "dashboard/vehicles.html",
            {
                "vehicles": [],

                "error": result.get(
                    "error",
                    "Unable to load vehicles."
                ),

                "search": search,

                "selected_status": status,

                "current_page": 1,

                "total_pages": 1,

                "total": 0,

                "pending": 0,

                "approved": 0,

                "rejected": 0,

                "suspended": 0,

                "sid": sid,
            },
        )

    # ==================================================
    # RESPONSE DATA
    # ==================================================

    response = result.get(
        "data",
        {}
    )

    if not isinstance(
        response,
        dict
    ):

        response = {}

    vehicles = response.get(
        "vehicles",
        []
    )

    if not isinstance(
        vehicles,
        list
    ):

        vehicles = []

    # ==================================================
    # TOTAL
    # ==================================================

    total = response.get(
        "total",
        len(vehicles)
    )

    # ==================================================
    # PAGINATION
    # ==================================================

    total_pages = response.get(
        "total_pages",
        1
    )

    current_page = response.get(
        "page",
        page
    )

    # ==================================================
    # STATUS COUNTS
    # ==================================================

    pending = 0
    approved = 0
    rejected = 0
    suspended = 0

    for vehicle in vehicles:

        vehicle_status = str(
            vehicle.get(
                "status",
                ""
            )
        ).strip().lower()

        if vehicle_status == "pending":

            pending += 1

        elif vehicle_status == "approved":

            approved += 1

        elif vehicle_status == "rejected":

            rejected += 1

        elif vehicle_status == "suspended":

            suspended += 1

    # ==================================================
    # CONTEXT
    # ==================================================

    context = {

        "vehicles": vehicles,

        "total": total,

        "pending": pending,

        "approved": approved,

        "rejected": rejected,

        "suspended": suspended,

        "search": search,

        "selected_status": status,

        "current_page": current_page,

        "total_pages": total_pages,

        "sid": sid,

    }

    # ==================================================
    # RENDER
    # ==================================================

    return render(
        request,
        "dashboard/vehicles.html",
        context,
    )


# ======================================================
# ADMIN VEHICLE DETAILS
# ======================================================

@admin_required
def admin_vehicle_details(request, vehicle_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get(
        "access_token"
    )

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # CHECK ADMIN ROLE
    # ========================================================

    role = tab_session.get(
        "role"
    )

    if role != "admin":

        return redirect(
            f"/home/?sid={sid}"
        )

    # ========================================================
    # GET VEHICLE DETAILS
    # ========================================================

    result = get_admin_vehicle_details(
        token=token,
        vehicle_id=vehicle_id,
    )

    # ========================================================
    # API ERROR
    # ========================================================

    if not result.get("success"):

        messages.error(
            request,
            result.get(
                "error",
                "Unable to load vehicle details."
            )
        )

        return redirect(
            f"/admin/vehicles/?sid={sid}"
        )

    # ========================================================
    # VEHICLE DATA
    # ========================================================

    vehicle = result.get(
        "data",
        {}
    )

    # ========================================================
    # VEHICLE IMAGES
    # ========================================================

    images = vehicle.get(
        "images",
        []
    )

    image_urls = []

    for image in images:

        if not image:
            continue

        if (
            image.startswith("http://")
            or image.startswith("https://")
        ):

            image_urls.append(
                image
            )

        else:

            image_urls.append(
                f"{FASTAPI_URL}/{image.lstrip('/')}"
            )

    vehicle["image_urls"] = image_urls

    # ========================================================
    # RENDER
    # ========================================================

    return render(
        request,
        "dashboard/vehicle_details.html",
        {
            "vehicle": vehicle,
            "sid": sid,
        },
    )


# ======================================================
# ADMIN VEHICLE DELETE
# ======================================================
@admin_required
def delete_admin_vehicle(request, vehicle_id):

    # ========================================================
    # ONLY POST ALLOWED
    # ========================================================

    if request.method != "POST":

        sid = request.GET.get("sid", "")

        return redirect(
            f"/admin/vehicles/?sid={sid}"
        )

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET ACCESS TOKEN
    # ========================================================

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # ADMIN ROLE CHECK
    # ========================================================

    if tab_session.get("role") != "admin":

        return redirect(
            f"/home/?sid={sid}"
        )

    # ========================================================
    # DELETE VEHICLE THROUGH FASTAPI
    # ========================================================

    result = delete_admin_vehicle_api(
        token=token,
        vehicle_id=vehicle_id,
    )

    # ========================================================
    # HANDLE RESULT
    # ========================================================

    if result.get("success"):

        messages.success(
            request,
            "Vehicle deleted successfully."
        )

    else:

        messages.error(
            request,
            result.get(
                "error",
                "Unable to delete vehicle."
            )
        )

    # ========================================================
    # RETURN TO ADMIN VEHICLES
    # ========================================================

    return redirect(
        f"/admin/vehicles/?sid={sid}"
    )


def admin_bookings(request):
    return render(request, "dashboard/bookings.html")

@admin_required
def admin_payments(request):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    # ========================================================
    # NOT LOGGED IN
    # ========================================================

    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # AUTH CHECK
    # ========================================================

    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":
        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET PAYMENTS
    # ========================================================

    result = get_admin_payments(token)

    if not result["success"]:

        messages.error(
            request,
            "Unable to fetch payments."
        )

        return render(
            request,
            "dashboard/payments.html",
            {
                "payments": [],
                "sid": sid,
            },
        )

    # ========================================================
    # SUCCESS
    # ========================================================

    return render(
        request,
        "dashboard/payments.html",
        {
            "payments": result["data"],
            "sid": sid,
        },
    )



@admin_required
def admin_payment_details(
    request,
    payment_id
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":
        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET PAYMENT
    # ========================================================

    result = get_admin_payment_details(
        token,
        payment_id,
    )

    # ========================================================
    # PAYMENT NOT FOUND
    # ========================================================

    if not result["success"]:

        messages.error(
            request,
            "Payment not found."
        )

        return sid_redirect(
            "admin_payments",
            sid,
        )

    # ========================================================
    # RENDER
    # ========================================================

    return render(
        request,
        "dashboard/payment_details.html",
        {
            "payment": result["data"],
            "sid": sid,
        },
    )


@admin_required
def admin_approve_refund(
    request,
    payment_id
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":
        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # APPROVE REFUND
    # ========================================================

    if request.method == "POST":

        result = approve_admin_refund(
            token,
            payment_id,
        )

        if result["success"]:

            messages.success(
                request,
                "Refund approved successfully."
            )

        else:

            messages.error(
                request,
                "Unable to approve refund."
            )

    # ========================================================
    # RETURN TO PAYMENT DETAILS
    # ========================================================

    return sid_redirect(
        "admin_payment_details",
        sid,
        payment_id=payment_id,
    )


@admin_required
def admin_delete_payment(
    request,
    payment_id
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET TOKEN
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":
        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # DELETE PAYMENT
    # ========================================================

    if request.method == "POST":

        result = delete_admin_payment(
            token,
            payment_id,
        )

        if result["success"]:

            messages.success(
                request,
                "Payment deleted successfully."
            )

        else:

            messages.error(
                request,
                "Unable to delete payment."
            )

    # ========================================================
    # RETURN TO PAYMENTS
    # ========================================================

    return sid_redirect(
        "admin_payments",
        sid,
    )


# ============================================================
# NOTIFICATIONS PAGE
# ============================================================

def notifications(request):

    # --------------------------------------------------------
    # GET TAB SESSION
    # --------------------------------------------------------

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # GET ACCESS TOKEN
    # --------------------------------------------------------

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # GET NOTIFICATIONS
    # --------------------------------------------------------

    notification_list = get_notifications(
        token
    )

    if notification_list is None:
        notification_list = []

    # --------------------------------------------------------
    # CONVERT MONGODB _id TO id
    # --------------------------------------------------------

    for notification in notification_list:

        if "_id" in notification:

            notification["id"] = str(
                notification["_id"]
            )

        elif "id" in notification:

            notification["id"] = str(
                notification["id"]
            )

    # --------------------------------------------------------
    # UNREAD COUNT
    # --------------------------------------------------------

    unread_result = unread_notifications(
        token
    )

    unread = unread_result.get(
        "unread",
        0
    )

    # --------------------------------------------------------
    # RENDER
    # --------------------------------------------------------

    return render(
        request,
        "notifications.html",
        {
            "notifications": notification_list,
            "unread": unread,
            "sid": sid,
        },
    )


# ============================================================
# MARK ONE NOTIFICATION AS READ
# ============================================================

def notification_read(
    request,
    notification_id
):

    # --------------------------------------------------------
    # TAB SESSION
    # --------------------------------------------------------

    tab_session, sid = require_tab_session(
        request
    )

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # TOKEN
    # --------------------------------------------------------

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # CALL FASTAPI
    # --------------------------------------------------------

    result = mark_notification_read(
        token,
        notification_id,
    )

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    if result.get("success"):

        messages.success(
            request,
            "Notification marked as read."
        )

    else:

        messages.error(
            request,
            result.get(
                "error",
                "Unable to mark notification as read."
            )
        )

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return sid_redirect(
        "notifications",
        sid,
    )


# ============================================================
# MARK ALL NOTIFICATIONS AS READ
# ============================================================

def notification_read_all(request):

    # --------------------------------------------------------
    # TAB SESSION
    # --------------------------------------------------------

    tab_session, sid = require_tab_session(
        request
    )

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # TOKEN
    # --------------------------------------------------------

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # CALL FASTAPI
    # --------------------------------------------------------

    result = mark_all_notifications(
        token
    )

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    if result.get("success"):

        messages.success(
            request,
            "All notifications marked as read."
        )

    else:

        messages.error(
            request,
            result.get(
                "error",
                "Unable to mark notifications as read."
            )
        )

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return sid_redirect(
        "notifications",
        sid,
    )


# ============================================================
# DELETE NOTIFICATION
# ============================================================

def notification_delete(
    request,
    notification_id
):

    # --------------------------------------------------------
    # ONLY POST
    # --------------------------------------------------------

    if request.method != "POST":

        sid = request.GET.get(
            "sid",
            ""
        )

        return redirect(
            f"/notifications/?sid={sid}"
        )

    # --------------------------------------------------------
    # TAB SESSION
    # --------------------------------------------------------

    tab_session, sid = require_tab_session(
        request
    )

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # TOKEN
    # --------------------------------------------------------

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # --------------------------------------------------------
    # CALL FASTAPI
    # --------------------------------------------------------

    result = delete_notification(
        token,
        notification_id,
    )

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    if result.get("success"):

        messages.success(
            request,
            "Notification deleted successfully."
        )

    else:

        messages.error(
            request,
            result.get(
                "error",
                "Unable to delete notification."
            )
        )

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return sid_redirect(
        "notifications",
        sid,
    )


# ============================================================
# NOTIFICATION POPUP API
# ============================================================

def notification_popup_data(request):

    # --------------------------------------------------------
    # TAB SESSION
    # --------------------------------------------------------

    tab_session, sid = require_tab_session(
        request
    )

    if not tab_session:

        return JsonResponse(
            {
                "success": False,
                "notifications": [],
            },
            status=401,
        )

    # --------------------------------------------------------
    # TOKEN
    # --------------------------------------------------------

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return JsonResponse(
            {
                "success": False,
                "notifications": [],
            },
            status=401,
        )

    # --------------------------------------------------------
    # GET NOTIFICATIONS
    # --------------------------------------------------------

    notification_list = get_notifications(
        token
    )

    if notification_list is None:

        notification_list = []

    # --------------------------------------------------------
    # ONLY UNREAD
    # --------------------------------------------------------

    unread_list = []

    for notification in notification_list:

        if not notification.get(
            "is_read",
            False
        ):

            notification_id = (
                notification.get("_id")
                or notification.get("id")
            )

            if notification_id:

                unread_list.append(
                    {
                        "id": str(
                            notification_id
                        ),
                        "title": notification.get(
                            "title",
                            "New Notification"
                        ),
                        "message": notification.get(
                            "message",
                            ""
                        ),
                    }
                )

    # --------------------------------------------------------
    # RETURN JSON
    # --------------------------------------------------------

    return JsonResponse(
        {
            "success": True,
            "notifications": unread_list,
        }
    )



from django.shortcuts import render

from .api import (
    get_all_vehicles,
    search_vehicles,
)


def vehicles(request):

    # ==========================================================
    # GET SID
    # ==========================================================

    sid = request.GET.get("sid")

    # ==========================================================
    # GET TAB SESSION
    # ==========================================================

    tab_session, session_sid = require_tab_session(request)

    if not tab_session:

        if not sid:
            sid = session_sid

        return sid_redirect(
            "login",
            sid,
        )

    if not sid:
        sid = session_sid

    # ==========================================================
    # GET TOKEN
    # ==========================================================

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ==========================================================
    # GET CURRENT CITY
    # ==========================================================

    city = tab_session.get(
        "city"
    )

    # ==========================================================
    # GET FILTER VALUES
    # ==========================================================

    location = request.GET.get(
        "location",
        ""
    ).strip()

    brand = request.GET.get(
        "brand",
        ""
    ).strip()

    fuel_type = request.GET.get(
        "fuel_type",
        ""
    ).strip()

    transmission = request.GET.get(
        "transmission",
        ""
    ).strip()

    min_price = request.GET.get(
        "min_price",
        ""
    ).strip()

    max_price = request.GET.get(
        "max_price",
        ""
    ).strip()

    # ==========================================================
    # VALIDATE PRICE
    # ==========================================================

    min_price_value = None
    max_price_value = None

    try:

        if min_price:
            min_price_value = float(
                min_price
            )

    except ValueError:

        messages.error(
            request,
            "Minimum price must be a valid number."
        )

        min_price_value = None

    try:

        if max_price:
            max_price_value = float(
                max_price
            )

    except ValueError:

        messages.error(
            request,
            "Maximum price must be a valid number."
        )

        max_price_value = None

    # ==========================================================
    # USE SELECTED CITY ONLY WHEN LOCATION FILTER IS EMPTY
    # ==========================================================

    api_location = location

    if not api_location and city:
        api_location = city

    # ==========================================================
    # GET VEHICLES FROM FASTAPI
    # ==========================================================

    data = get_all_vehicles(

        location=api_location,

        brand=brand or None,

        fuel_type=fuel_type or None,

        transmission=transmission or None,

        min_price=min_price_value,

        max_price=max_price_value,

        token=token,
    )

    print("=" * 60)
    print("DJANGO VEHICLES VIEW")
    print("CITY:", city)
    print("LOCATION:", api_location)
    print("BRAND:", brand)
    print("FUEL:", fuel_type)
    print("TRANSMISSION:", transmission)
    print("MIN PRICE:", min_price_value)
    print("MAX PRICE:", max_price_value)
    print("API DATA:", data)
    print("=" * 60)

    # ==========================================================
    # HANDLE API ERROR
    # ==========================================================

    if not isinstance(
        data,
        dict
    ):

        messages.error(
            request,
            "Invalid response from vehicle server."
        )

        vehicles_list = []

    elif data.get("success") is False:

        error = data.get(
            "error",
            "Unable to load vehicles."
        )

        messages.error(
            request,
            str(error)
        )

        vehicles_list = []

    else:

        # ======================================================
        # HANDLE FASTAPI RESPONSE
        #
        # {
        #     "vehicles": {
        #         "page": 1,
        #         "limit": 10,
        #         "total": 4,
        #         "total_pages": 1,
        #         "vehicles": [...]
        #     }
        # }
        # ======================================================

        vehicles_data = data.get(
            "vehicles",
            []
        )

        if isinstance(
            vehicles_data,
            dict
        ):

            vehicles_list = vehicles_data.get(
                "vehicles",
                []
            )

        elif isinstance(
            vehicles_data,
            list
        ):

            vehicles_list = vehicles_data

        else:

            vehicles_list = []

    # ==========================================================
    # SAFETY CHECK
    # ==========================================================

    if not isinstance(
        vehicles_list,
        list
    ):

        vehicles_list = []

    # ==========================================================
    # PREPARE IMAGE URL
    # ==========================================================

    for vehicle in vehicles_list:

        if not isinstance(
            vehicle,
            dict
        ):
            continue

        images = vehicle.get(
            "images",
            []
        )

        if not isinstance(
            images,
            list
        ):

            images = []

        # ------------------------------------------------------
        # First image
        # ------------------------------------------------------

        if images:

            image = images[0]

            if image:

                image = str(
                    image
                ).replace(
                    "\\",
                    "/"
                ).lstrip("/")

                vehicle["image_url"] = (
                    f"{FASTAPI_URL}/{image}"
                )

            else:

                vehicle["image_url"] = ""

        else:

            vehicle["image_url"] = ""

    # ==========================================================
    # RENDER
    # ==========================================================

    return render(
        request,
        "customer/vehicles.html",
        {
            "vehicles": vehicles_list,

            "selected_city": city,

            "sid": sid,

            # Filter values
            "location": location,
            "brand": brand,
            "fuel_type": fuel_type,
            "transmission": transmission,
            "min_price": min_price,
            "max_price": max_price,
        }
    )


def vehicle_details(
    request,
    vehicle_id,
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET AUTH DATA
    # ========================================================

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # ========================================================
    # TOKEN CHECK
    # ========================================================

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # ALLOWED ROLES
    # ========================================================

    if role not in (
        "customer",
        "owner",
        "admin",
    ):

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET VEHICLE
    # ========================================================

    try:

        response = requests.get(
            f"{FASTAPI_URL}/vehicles/{vehicle_id}",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

    except requests.RequestException:

        messages.error(
            request,
            "Unable to connect to the backend server."
        )

        return sid_redirect(
            "vehicles",
            sid,
        )

    # ========================================================
    # TOKEN EXPIRED
    # ========================================================

    if response.status_code == 401:

        delete_tab_session(
            sid
        )

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # API ERROR
    # ========================================================

    if response.status_code != 200:

        messages.error(
            request,
            "Unable to load vehicle details."
        )

        return sid_redirect(
            "vehicles",
            sid,
        )

    # ========================================================
    # VEHICLE DATA
    # ========================================================

    vehicle = response.json()

    # ========================================================
    # IMAGE URLS
    # ========================================================

    image_urls = []

    for image in vehicle.get(
        "images",
        []
    ):

        if not image:
            continue

        if (
            image.startswith("http://")
            or image.startswith("https://")
        ):

            image_urls.append(
                image
            )

        else:

            image_path = (
                str(image)
                .replace("\\", "/")
                .lstrip("/")
            )

            image_urls.append(
                f"{FASTAPI_URL}/{image_path}"
            )

    vehicle["image_urls"] = (
        image_urls
    )

    # ========================================================
    # REVIEWS
    # ========================================================

    reviews = []

    average_rating = vehicle.get(
        "average_rating",
        0
    )

    total_reviews = vehicle.get(
        "total_reviews",
        0
    )

    reviews_result = get_vehicle_reviews(
        vehicle_id
    )

    if (
        isinstance(
            reviews_result,
            dict
        )
        and reviews_result.get(
            "success"
        )
    ):

        review_data = (
            reviews_result.get(
                "data"
            )
            or {}
        )

        reviews = review_data.get(
            "reviews",
            []
        )

        average_rating = (
            review_data.get(
                "average_rating",
                average_rating
            )
        )

        total_reviews = (
            review_data.get(
                "total_reviews",
                total_reviews
            )
        )

    # ========================================================
    # RENDER
    # ========================================================

    return render(
        request,
        "customer/vehicle_details.html",
        {
            "vehicle": vehicle,

            "reviews": reviews,

            "average_rating":
                average_rating,

            "total_reviews":
                total_reviews,

            "sid": sid,

            "tab_session":
                tab_session,
        },
    )

def book_vehicle(request, vehicle_id):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "customer":
        return redirect(f"/?sid={sid}")

    vehicle = get_vehicle(vehicle_id)

    if not vehicle:

        return render(
            request,
            "customer/book_vehicle.html",
            {
                "error": "Vehicle not found."
            },
        )

    if request.method == "POST":

        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")
        coupon_code = request.POST.get("coupon_code")

        result = create_booking(
            token,
            vehicle_id,
            start_date,
            end_date,
            coupon_code,
        )

        if result["success"]:

            return redirect(f"/customer/bookings/?sid={sid}")

        if result["error"] == (
            "Please upload your Aadhaar and Driving License before booking any vehicle."
        ):

            messages.warning(
                request,
                "Upload your Aadhaar and Driving License before booking."
            )

            return redirect(f"/customer/documents/?sid={sid}")

        return render(
            request,
            "customer/book_vehicle.html",
            {
                "vehicle": vehicle,
                "vehicle_id": vehicle_id,
                "error": result["error"],
            },
        )

    return render(
        request,
        "customer/book_vehicle.html",
        {
            "vehicle": vehicle,
            "vehicle_id": vehicle_id,
        },
    )


def my_bookings(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "customer":
        return redirect(f"/?sid={sid}")

    result = get_my_bookings(token)

    if not result["success"]:

        return render(
            request,
            "customer/my_bookings.html",
            {
                "bookings": [],
                "error": result["error"],
            },
        )

    bookings = result["data"]

    return render(
        request,
        "customer/my_bookings.html",
        {
            "bookings": bookings,
        },
    )

def owner_bookings(request):

    # ==========================================
    # TAB SESSION
    # ==========================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    print("=" * 60)
    print("OWNER BOOKINGS")
    print("SID:", sid)
    print("ROLE:", role)
    print("=" * 60)

    # ==========================================
    # TOKEN CHECK
    # ==========================================

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ==========================================
    # ROLE CHECK
    # ==========================================

    if role != "owner":
        return redirect(
            f"/?sid={sid}"
        )

    # ==========================================
    # GET OWNER BOOKINGS
    # ==========================================

    result = get_owner_bookings(token)

    print("=" * 60)
    print("OWNER BOOKINGS API RESPONSE:")
    print(result)
    print("=" * 60)

    # ==========================================
    # API ERROR
    # ==========================================

    if not result.get("success"):

        return render(
            request,
            "owner/bookings.html",
            {
                "bookings": [],
                "error": result.get("error"),
                "sid": sid,
            },
        )

    # ==========================================
    # GET BOOKINGS
    # ==========================================

    bookings = result.get(
        "data",
        []
    )

    print(
        "NUMBER OF BOOKINGS:",
        len(bookings)
    )

    # ==========================================
    # ATTACH CUSTOMER DOCUMENTS
    # ==========================================

    for booking in bookings:

        # Default
        booking["documents"] = None

        print("=" * 60)

        print(
            "BOOKING ID:",
            booking.get("id")
        )

        print(
            "CUSTOMER ID:",
            booking.get("customer_id")
        )

        # --------------------------------------
        # CUSTOMER ID
        # --------------------------------------

        customer_id = booking.get(
            "customer_id"
        )

        if not customer_id:

            print(
                "CUSTOMER ID NOT FOUND"
            )

            continue

        # --------------------------------------
        # GET DOCUMENTS
        # --------------------------------------

        document_result = get_customer_documents(
            token,
            customer_id,
        )

        print(
            "CUSTOMER DOCUMENT RESULT:"
        )

        print(
            document_result
        )

        # --------------------------------------
        # DOCUMENTS FOUND
        # --------------------------------------

        if document_result.get(
            "success"
        ):

            booking["documents"] = (
                document_result.get(
                    "data"
                )
            )

            print(
                "ATTACHED DOCUMENTS:",
                booking["documents"]
            )

        # --------------------------------------
        # DOCUMENTS NOT FOUND
        # --------------------------------------

        else:

            booking["documents"] = None

            print(
                "DOCUMENT NOT FOUND"
            )

    # ==========================================
    # FINAL BOOKINGS
    # ==========================================

    print("=" * 60)
    print("FINAL BOOKINGS:")
    print(bookings)
    print("=" * 60)

    # ==========================================
    # RENDER PAGE
    # ==========================================

    return render(
        request,
        "owner/bookings.html",
        {
            "bookings": bookings,
            "sid": sid,
        },
    )

def accept_booking(request, booking_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET AUTH DATA
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # OWNER CHECK
    # ========================================================

    if role != "owner":
        return redirect(
            f"/?sid={sid}"
        )

    # ========================================================
    # POST ONLY
    # ========================================================

    if request.method != "POST":

        return redirect(
            f"/owner/bookings/?sid={sid}"
        )

    # ========================================================
    # ACCEPT BOOKING THROUGH FASTAPI
    # ========================================================

    result = accept_booking_api(
        token,
        booking_id,
    )

    # ========================================================
    # API ERROR
    # ========================================================

    if not result.get("success"):

        bookings_result = get_owner_bookings(
            token
        )

        bookings = (
            bookings_result.get("data", [])
            if bookings_result.get("success")
            else []
        )

        return render(
            request,
            "owner/bookings.html",
            {
                "bookings": bookings,
                "error": result.get(
                    "error",
                    "Unable to accept booking."
                ),
                "sid": sid,
            },
        )

    # ========================================================
    # SUCCESS
    # ========================================================

    messages.success(
        request,
        "Booking accepted successfully."
    )

    return redirect(
        f"/owner/bookings/?sid={sid}"
    )



def reject_booking(request, booking_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # GET AUTH DATA
    # ========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ========================================================
    # OWNER CHECK
    # ========================================================

    if role != "owner":
        return redirect(
            f"/?sid={sid}"
        )

    # ========================================================
    # POST ONLY
    # ========================================================

    if request.method != "POST":

        return redirect(
            f"/owner/bookings/?sid={sid}"
        )

    # ========================================================
    # REJECT BOOKING
    # ========================================================

    result = reject_booking_api(
        token,
        booking_id,
    )

    # ========================================================
    # API ERROR
    # ========================================================

    if not result.get("success"):

        bookings_result = get_owner_bookings(
            token
        )

        bookings = (
            bookings_result.get("data", [])
            if bookings_result.get("success")
            else []
        )

        return render(
            request,
            "owner/bookings.html",
            {
                "bookings": bookings,
                "error": result.get(
                    "error",
                    "Unable to reject booking."
                ),
                "sid": sid,
            },
        )

    # ========================================================
    # SUCCESS
    # ========================================================

    messages.success(
        request,
        "Booking rejected successfully."
    )

    return redirect(
        f"/owner/bookings/?sid={sid}"
    )

def cancel_booking(request, booking_id):

    # =========================================================
    # 1. GET TAB SESSION
    # =========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return redirect(
            f"/login/?sid={sid}"
        )

    # =========================================================
    # 2. GET TOKEN AND ROLE
    # =========================================================

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # =========================================================
    # 3. TOKEN CHECK
    # =========================================================

    if not token:

        return redirect(
            f"/login/?sid={sid}"
        )

    # =========================================================
    # 4. CUSTOMER ONLY
    # =========================================================

    if role != "customer":

        return redirect(
            f"/?sid={sid}"
        )

    # =========================================================
    # 5. POST ONLY
    # =========================================================

    if request.method != "POST":

        return redirect(
            f"/customer/bookings/?sid={sid}"
        )

    # =========================================================
    # 6. GET CANCELLATION REASON
    # =========================================================

    cancellation_reason = (
        request.POST.get(
            "cancellation_reason",
            ""
        ).strip()
    )

    if not cancellation_reason:

        cancellation_reason = (
            "Cancelled by customer"
        )

    # =========================================================
    # 7. CALL FASTAPI
    # =========================================================

    result = cancel_booking_api(
        token=token,
        booking_id=booking_id,
        cancellation_reason=cancellation_reason
    )

    # =========================================================
    # 8. ERROR
    # =========================================================

    if not result.get("success"):

        messages.error(
            request,
            result.get(
                "error",
                "Unable to cancel booking."
            )
        )

        return redirect(
            f"/customer/bookings/?sid={sid}"
        )

    # =========================================================
    # 9. SUCCESS
    # =========================================================

    cancelled_booking = result.get(
        "data",
        {}
    )

    refund_amount = cancelled_booking.get(
        "refund_amount",
        0
    )

    refund_status = cancelled_booking.get(
        "refund_status",
        "Not Applicable"
    )

    # =========================================================
    # 10. SUCCESS MESSAGE
    # =========================================================

    if refund_status == "Pending":

        messages.success(
            request,
            (
                "Booking cancelled successfully. "
                f"Refund amount: ₹{refund_amount}. "
                "Refund is pending admin approval."
            )
        )

    elif refund_status == "Not Applicable":

        messages.success(
            request,
            "Booking cancelled successfully."
        )

    else:

        messages.success(
            request,
            (
                "Booking cancelled successfully. "
                f"Refund status: {refund_status}."
            )
        )

    # =========================================================
    # 11. RETURN TO BOOKINGS
    # =========================================================

    return redirect(
        f"/customer/bookings/?sid={sid}"
    )



def start_trip(request, booking_id):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "owner":
        return redirect(f"/?sid={sid}")

    if request.method != "POST":
        return redirect(f"/owner/bookings/?sid={sid}")

    try:

        response = requests.put(
            f"{FASTAPI_URL}/bookings/{booking_id}/start",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        if response.status_code == 401:

            if response.status_code == 401:
                return redirect(f"/login/?sid={sid}")

        if response.status_code == 200:

            messages.success(
                request,
                "Trip started successfully."
            )

        else:

            try:
                error_message = response.json().get(
                    "detail",
                    "Unable to start trip."
                )

            except Exception:
                error_message = "Unable to start trip."

            messages.error(
                request,
                error_message,
            )

    except requests.RequestException:

        messages.error(
            request,
            "Unable to connect to the backend server."
        )

    return redirect(f"/owner/bookings/?sid={sid}")


def complete_trip(request, booking_id):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "owner":
        return redirect(f"/?sid={sid}")

    if request.method != "POST":
        return redirect(f"/owner/bookings/?sid={sid}")

    try:

        response = requests.put(
            f"{FASTAPI_URL}/bookings/{booking_id}/complete",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        if response.status_code == 401:

            if response.status_code == 401:
                return redirect(f"/login/?sid={sid}")

        if response.status_code == 200:

            messages.success(
                request,
                "Trip completed successfully."
            )

        else:

            try:
                error_message = response.json().get(
                    "detail",
                    "Unable to complete trip."
                )

            except Exception:
                error_message = "Unable to complete trip."

            messages.error(
                request,
                error_message,
            )

    except requests.RequestException:

        messages.error(
            request,
            "Unable to connect to the backend server."
        )

    return redirect(f"/owner/bookings/?sid={sid}")




def verify_customer_documents_view(request, user_id):

    print("=" * 70)
    print("VERIFY CUSTOMER DOCUMENTS VIEW")
    print("METHOD:", request.method)
    print("USER ID:", user_id)
    print("=" * 70)

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    print("ROLE:", role)
    print("TOKEN EXISTS:", bool(token))

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "owner":
        return redirect(f"/?sid={sid}")

    # Only allow POST from the browser form
    if request.method != "POST":
        return redirect(
            f"/owner/documents/{user_id}/?sid={sid}"
        )

    # ==========================================================
    # CALL FASTAPI
    # ==========================================================

    result = verify_customer_documents(
        token,
        user_id,
    )

    print("=" * 70)
    print("VERIFY CUSTOMER DOCUMENTS API RESULT:")
    print(result)
    print("=" * 70)

    # ==========================================================
    # API FAILED
    # ==========================================================

    if not result or not result.get("success"):

        error = "Unable to verify customer documents."

        if result:
            error = result.get(
                "error",
                "Unable to verify customer documents."
            )

        print("VERIFICATION ERROR:", error)

        document_result = get_customer_documents(
            token,
            user_id,
        )

        documents = None

        if document_result and document_result.get("success"):
            documents = document_result.get("data")

        return render(
            request,
            "owner/customer_document.html",
            {
                "documents": documents,
                "error": error,
                "sid": sid,
                "user_id": user_id,
            },
        )

    # ==========================================================
    # SUCCESS
    # ==========================================================

    print("=" * 70)
    print("DOCUMENT VERIFICATION SUCCESSFUL")
    print("=" * 70)

    # Get updated documents
    document_result = get_customer_documents(
        token,
        user_id,
    )

    documents = None

    if document_result and document_result.get("success"):
        documents = document_result.get("data")

    return render(
        request,
        "owner/customer_document.html",
        {
            "documents": documents,
            "success": True,
            "success_message": "Customer documents verified successfully.",
            "sid": sid,
            "user_id": user_id,
        },
    )


def view_customer_documents(request, user_id):

    # ==========================================
    # GET TAB SESSION
    # ==========================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ==========================================
    # GET TOKEN
    # ==========================================

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # ==========================================
    # TOKEN CHECK
    # ==========================================

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ==========================================
    # OWNER ONLY
    # ==========================================

    if role != "owner":
        return redirect(
            f"/?sid={sid}"
        )

    # ==========================================
    # GET CUSTOMER DOCUMENTS
    # ==========================================

    document_result = get_customer_documents(
        token,
        user_id,
    )

    print("=" * 60)
    print("VIEW CUSTOMER DOCUMENTS")
    print("USER ID:", user_id)
    print("DOCUMENT RESULT:")
    print(document_result)
    print("=" * 60)

    # ==========================================
    # DOCUMENT API FAILED
    # ==========================================

    if not document_result.get(
        "success"
    ):

        return render(
            request,
            "customer_document.html",
            {
                "documents": None,
                "error": document_result.get(
                    "error",
                    "Customer documents could not be loaded."
                ),
                "sid": sid,
            },
        )

    # ==========================================
    # GET DOCUMENT DATA
    # ==========================================

    documents = document_result.get(
        "data"
    )

    # ==========================================
    # RENDER CUSTOMER DOCUMENT PAGE
    # ==========================================

    return render(
        request,
        "customer_document.html",
        {
            "documents": documents,
            "sid": sid,
            "user_id": user_id,
        },
    )



def add_vehicle(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "owner":
        return redirect(f"/?sid={sid}")

    if request.method == "POST":

        try:

            vehicle_data = {
                "brand": request.POST.get("brand"),
                "model": request.POST.get("model"),
                "year": int(request.POST.get("year")),
                "fuel_type": request.POST.get("fuel_type"),
                "transmission": request.POST.get("transmission"),
                "seating_capacity": int(
                    request.POST.get("seating_capacity")
                ),
                "mileage": float(
                    request.POST.get("mileage")
                ),
                "rental_price": float(
                    request.POST.get("rental_price")
                ),
                "location": request.POST.get("location"),
                "description": request.POST.get("description"),
                "availability": True,
            }

        except (ValueError, TypeError):

            return render(
                request,
                "owner/add_vehicle.html",
                {
                    "error": "Please enter valid vehicle information."
                },
            )

        result = create_vehicle(
            vehicle_data,
            token,
        )

        if not result["success"]:

            return render(
                request,
                "owner/add_vehicle.html",
                {
                    "error": result["error"],
                },
            )

        vehicle = result["data"]

        vehicle_id = vehicle.get("id")

        if not vehicle_id:

            return render(
                request,
                "owner/add_vehicle.html",
                {
                    "error": "Vehicle created but vehicle ID was not returned."
                },
            )

        images = request.FILES.getlist("images")

        if images:

            image_result = upload_vehicle_images(
                vehicle_id,
                images,
                token,
            )

            if not image_result["success"]:

                return render(
                    request,
                    "owner/add_vehicle.html",
                    {
                        "error": (
                            "Vehicle was created, but image upload failed: "
                            + image_result["error"]
                        )
                    },
                )

        return redirect(f"/owner/dashboard/?sid={sid}")

    return render(
        request,
        "owner/add_vehicle.html",
    )


def owner_vehicles(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    if not token:
        return redirect(f"/login/?sid={sid}")

    if role != "owner":
        return redirect(f"/?sid={sid}")

    result = get_my_vehicles(token)

    vehicles = []

    if result["success"]:

        vehicles = result["data"]

        for vehicle in vehicles:

            images = vehicle.get("images", [])

            if images:
                image = images[0].replace("\\", "/").lstrip("/")

                vehicle["image_url"] = (
                    f"http://127.0.0.1:8000/{image}"
                )

            else:
                vehicle["image_url"] = ""

    return render(
        request,
        "owner/my_vehicles.html",
        {
            "vehicles": vehicles,
            "error": None if result["success"] else result.get("error"),
            "sid": sid,
        },
    )


def delete_vehicle(request, vehicle_id):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return redirect(f"/login/?sid={sid}")

    token = tab_session.get("access_token")
    role = tab_session.get("role")
    current_user_id = tab_session.get("user_id")
    if not token:

        return redirect(f"/login/?sid={sid}")

    if role != "owner":
        return redirect(f"/?sid={sid}")

    vehicle = get_vehicle(vehicle_id)

    if not vehicle:
        return sid_redirect("owner_vehicles",sid,)

    if vehicle.get("owner_id") != current_user_id:
        return sid_redirect("owner_vehicles",sid,)

    if request.method == "POST":

        result = delete_vehicle_api(
            vehicle_id,
            token,
        )

        if result["success"]:
            return redirect(f"/owner/vehicles/?sid={sid}")

        return render(
            request,
            "owner/delete_vehicle.html",
            {
                "vehicle": vehicle,
                "error": result["error"],
            },
        )

    return render(
        request,
        "owner/delete_vehicle.html",
        {
            "vehicle": vehicle,
            "sid":sid,
        },
    )

def manage_vehicle_images(request, vehicle_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    # ========================================================
    # NOT LOGGED IN
    # ========================================================
    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER INFORMATION
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")
    current_user_id = tab_session.get("user_id")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # OWNER CHECK
    # ========================================================
    if role != "owner":
        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET VEHICLE
    # ========================================================
    vehicle = get_vehicle(vehicle_id)

    if not vehicle:
        return sid_redirect(
            "owner_vehicles",
            sid,
        )

    # ========================================================
    # OWNER OWNERSHIP CHECK
    # ========================================================
    if vehicle.get("owner_id") != current_user_id:
        return sid_redirect(
            "owner_vehicles",
            sid,
        )

    error = None
    success = None

    # ========================================================
    # UPLOAD IMAGES
    # ========================================================
    if request.method == "POST":

        images = request.FILES.getlist("images")

        if not images:

            error = "Please select at least one image."

        else:

            result = upload_vehicle_images(
                vehicle_id,
                images,
                token,
            )

            if result["success"]:

                success = "Images uploaded successfully."

                # Refresh vehicle after upload
                vehicle = get_vehicle(
                    vehicle_id
                )

            else:

                error = result["error"]

    # ========================================================
    # CREATE IMAGE URLS
    # ========================================================
    vehicle_images = []

    for image in vehicle.get("images", []):

        clean_path = (
            image
            .replace("\\", "/")
            .lstrip("/")
        )

        vehicle_images.append(
            {
                "path": clean_path,
                "url": f"{FASTAPI_URL}/{clean_path}",
            }
        )

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "owner/manage_vehicle_images.html",
        {
            "vehicle": vehicle,
            "vehicle_images": vehicle_images,
            "error": error,
            "success": success,
            "sid": sid,
        },
    )


def delete_vehicle_image_view(request, vehicle_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    # ========================================================
    # NOT LOGGED IN
    # ========================================================
    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER INFORMATION
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")
    current_user_id = tab_session.get("user_id")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # OWNER CHECK
    # ========================================================
    if role != "owner":
        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # ONLY POST ALLOWED
    # ========================================================
    if request.method != "POST":

        return sid_redirect(
            "manage_vehicle_images",
            sid,
            vehicle_id=vehicle_id,
        )

    # ========================================================
    # GET VEHICLE
    # ========================================================
    vehicle = get_vehicle(
        vehicle_id
    )

    if not vehicle:

        return sid_redirect(
            "owner_vehicles",
            sid,
        )

    # ========================================================
    # OWNERSHIP CHECK
    # ========================================================
    if vehicle.get("owner_id") != current_user_id:

        return sid_redirect(
            "owner_vehicles",
            sid,
        )

    # ========================================================
    # GET IMAGE PATH
    # ========================================================
    image_path = request.POST.get(
        "image_path"
    )

    if not image_path:

        return sid_redirect(
            "manage_vehicle_images",
            sid,
            vehicle_id=vehicle_id,
        )

    # ========================================================
    # DELETE IMAGE
    # ========================================================
    result = delete_vehicle_image_api(
        vehicle_id,
        image_path,
        token,
    )

    if not result["success"]:

        print(
            "DELETE IMAGE FAILED:",
            result.get("error"),
        )

    # ========================================================
    # RETURN TO IMAGE MANAGEMENT
    # ========================================================
    return sid_redirect(
        "manage_vehicle_images",
        sid,
        vehicle_id=vehicle_id,
    )



def pay_booking(request, booking_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET CUSTOMER BOOKINGS
    # ========================================================
    result = get_my_bookings(
        token
    )

    if not result.get("success"):

        return render(
            request,
            "customer/pay_booking.html",
            {
                "booking": None,
                "error": result.get(
                    "error",
                    "Unable to load booking.",
                ),
                "sid": sid,
            },
        )

    bookings = result.get(
        "data",
        [],
    )

    # ========================================================
    # FIND BOOKING
    # ========================================================
    booking = None

    for item in bookings:

        if item.get("id") == booking_id:

            booking = item
            break

    # ========================================================
    # BOOKING NOT FOUND
    # ========================================================
    if booking is None:

        return sid_redirect(
            "my_bookings",
            sid,
        )

    # ========================================================
    # CHECK BOOKING STATUS
    # ========================================================
    booking_status = str(
        booking.get(
            "status",
            "",
        )
    ).lower()

    if booking_status != "accepted":

        return sid_redirect(
            "my_bookings",
            sid,
        )

    # ========================================================
    # CHECK PAYMENT STATUS
    # ========================================================
    payment_status = str(
        booking.get(
            "payment_status",
            "",
        )
    ).lower()

    if payment_status == "paid":

        return sid_redirect(
            "my_payments",
            sid,
        )

    error = None

    # ========================================================
    # PAYMENT SUBMITTED
    # ========================================================
    if request.method == "POST":

        payment_method = request.POST.get(
            "payment_method"
        )

        allowed_methods = [
            "UPI",
            "Card",
            "Net Banking",
            "Cash",
        ]

        if payment_method not in allowed_methods:

            error = (
                "Please select a valid payment method."
            )

        else:

            result = pay_booking_api(
                booking_id,
                payment_method,
                token,
            )

            if result.get("success"):

                payment = result.get(
                    "data"
                )

                if payment and payment.get("id"):

                    return sid_redirect(
                        "payment_success",
                        sid,
                        payment_id=payment["id"],
                    )

                error = (
                    "Payment completed but payment ID "
                    "was not returned."
                )

            else:

                error = result.get(
                    "error",
                    "Payment failed.",
                )

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "customer/pay_booking.html",
        {
            "booking": booking,
            "error": error,
            "sid": sid,
        },
    )



def my_payments(request):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET PAYMENTS
    # ========================================================
    payments = get_my_payments_api(
        token
    )

    if not isinstance(
        payments,
        list,
    ):
        payments = []

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "customer/my_payments.html",
        {
            "payments": payments,
            "sid": sid,
        },
    )


def payment_success(request, payment_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET PAYMENT
    # ========================================================
    payment = get_payment_details_api(
        payment_id,
        token,
    )

    if not payment:

        return sid_redirect(
            "my_payments",
            sid,
        )

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "customer/payment_success.html",
        {
            "payment": payment,
            "sid": sid,
        },
    )


def owner_payments(request):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # OWNER CHECK
    # ========================================================
    if role != "owner":

        if role == "customer":

            return sid_redirect(
                "customer_dashboard",
                sid,
            )

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET PAYMENTS
    # ========================================================
    result = get_owner_payments(
        token
    )

    payments = []
    error = None

    if result["success"]:

        payments = result["data"]

    else:

        error = result["error"]

    # ========================================================
    # CALCULATE STATISTICS
    # ========================================================
    total_revenue = 0
    total_transactions = len(
        payments
    )

    paid_transactions = 0
    refunded_transactions = 0

    for payment in payments:

        status = payment.get(
            "payment_status"
        )

        amount = float(
            payment.get(
                "amount",
                0,
            ) or 0
        )

        if status == "Paid":

            total_revenue += amount
            paid_transactions += 1

        elif status == "Refunded":

            refunded_transactions += 1

    # ========================================================
    # CONTEXT
    # ========================================================
    context = {
        "payments": payments,
        "total_revenue": total_revenue,
        "total_transactions": total_transactions,
        "paid_transactions": paid_transactions,
        "refunded_transactions": refunded_transactions,
        "error": error,
        "sid": sid,
    }

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "owner/payments.html",
        context,
    )



def write_review(request, booking_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET BOOKINGS
    # ========================================================
    try:

        response = requests.get(
            f"{FASTAPI_URL}/bookings/my",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

    except requests.RequestException:

        messages.error(
            request,
            "Unable to connect to the backend server."
        )

        return sid_redirect(
            "my_bookings",
            sid,
        )

    # ========================================================
    # TOKEN EXPIRED
    # ========================================================
    if response.status_code == 401:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # OTHER API ERROR
    # ========================================================
    if response.status_code != 200:

        messages.error(
            request,
            "Unable to load booking."
        )

        return sid_redirect(
            "my_bookings",
            sid,
        )

    bookings = response.json()

    # ========================================================
    # FIND BOOKING
    # ========================================================
    booking = next(
        (
            item
            for item in bookings
            if item.get("id") == booking_id
        ),
        None,
    )

    if booking is None:

        messages.error(
            request,
            "Booking not found."
        )

        return sid_redirect(
            "my_bookings",
            sid,
        )

    # ========================================================
    # COMPLETED CHECK
    # ========================================================
    if booking.get("status") != "Completed":

        messages.error(
            request,
            "You can review only completed trips."
        )

        return sid_redirect(
            "my_bookings",
            sid,
        )

    # ========================================================
    # POST
    # ========================================================
    if request.method == "POST":

        rating = request.POST.get(
            "rating"
        )

        review_text = request.POST.get(
            "review",
            "",
        ).strip()

        try:

            rating = int(rating)

        except (
            TypeError,
            ValueError,
        ):

            rating = 0

        # ====================================================
        # RATING VALIDATION
        # ====================================================
        if rating < 1 or rating > 5:

            return render(
                request,
                "customer/write_review.html",
                {
                    "booking": booking,
                    "error": (
                        "Please select a rating "
                        "between 1 and 5."
                    ),
                    "sid": sid,
                },
            )

        # ====================================================
        # REVIEW TEXT VALIDATION
        # ====================================================
        if not review_text:

            return render(
                request,
                "customer/write_review.html",
                {
                    "booking": booking,
                    "error": (
                        "Please enter your review."
                    ),
                    "sid": sid,
                },
            )

        # ====================================================
        # CREATE REVIEW
        # ====================================================
        result = create_review(
            token,
            booking["id"],
            booking["vehicle_id"],
            rating,
            review_text,
        )

        if result["success"]:

            messages.success(
                request,
                "Your review has been submitted successfully."
            )

            return sid_redirect(
                "my_bookings",
                sid,
            )

        return render(
            request,
            "customer/write_review.html",
            {
                "booking": booking,
                "error": result["error"],
                "sid": sid,
            },
        )

    # ========================================================
    # GET
    # ========================================================
    return render(
        request,
        "customer/write_review.html",
        {
            "booking": booking,
            "sid": sid,
        },
    )



def my_reviews(request):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        messages.error(
            request,
            "Please login to view your reviews."
        )

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        messages.error(
            request,
            "Please login to view your reviews."
        )

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        messages.error(
            request,
            (
                "Reviews are available for customers only. "
                f"Current role: {role}"
            ),
        )

        return sid_redirect(
            "customer_dashboard",
            sid,
        )

    # ========================================================
    # GET REVIEWS
    # ========================================================
    result = get_my_reviews(
        token
    )

    if not result["success"]:

        return render(
            request,
            "customer/my_reviews.html",
            {
                "reviews": [],
                "error": result["error"],
                "sid": sid,
            },
        )

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "customer/my_reviews.html",
        {
            "reviews": result["data"],
            "sid": sid,
        },
    )


def edit_review(request, review_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET REVIEWS
    # ========================================================
    reviews_result = get_my_reviews(
        token
    )

    if not reviews_result["success"]:

        messages.error(
            request,
            reviews_result["error"],
        )

        return sid_redirect(
            "my_reviews",
            sid,
        )

    # ========================================================
    # FIND REVIEW
    # ========================================================
    review = next(
        (
            item
            for item in reviews_result["data"]
            if item.get("id") == review_id
        ),
        None,
    )

    if review is None:

        messages.error(
            request,
            "Review not found."
        )

        return sid_redirect(
            "my_reviews",
            sid,
        )

    # ========================================================
    # POST
    # ========================================================
    if request.method == "POST":

        rating = request.POST.get(
            "rating"
        )

        review_text = request.POST.get(
            "review",
            "",
        ).strip()

        try:

            rating = int(rating)

        except (
            TypeError,
            ValueError,
        ):

            rating = 0

        # ====================================================
        # RATING VALIDATION
        # ====================================================
        if rating < 1 or rating > 5:

            return render(
                request,
                "customer/edit_review.html",
                {
                    "review": review,
                    "error": (
                        "Please select a rating "
                        "between 1 and 5."
                    ),
                    "sid": sid,
                },
            )

        # ====================================================
        # TEXT VALIDATION
        # ====================================================
        if not review_text:

            return render(
                request,
                "customer/edit_review.html",
                {
                    "review": review,
                    "error": "Review cannot be empty.",
                    "sid": sid,
                },
            )

        # ====================================================
        # UPDATE REVIEW
        # ====================================================
        result = update_review_api(
            token,
            review_id,
            rating,
            review_text,
        )

        if result["success"]:

            messages.success(
                request,
                "Review updated successfully."
            )

            return sid_redirect(
                "my_reviews",
                sid,
            )

        return render(
            request,
            "customer/edit_review.html",
            {
                "review": review,
                "error": result["error"],
                "sid": sid,
            },
        )

    # ========================================================
    # GET
    # ========================================================
    return render(
        request,
        "customer/edit_review.html",
        {
            "review": review,
            "sid": sid,
        },
    )

def delete_review(request, review_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # POST ONLY
    # ========================================================
    if request.method != "POST":

        return sid_redirect(
            "my_reviews",
            sid,
        )

    # ========================================================
    # DELETE REVIEW
    # ========================================================
    result = delete_review_api(
        token,
        review_id,
    )

    # ========================================================
    # MESSAGE
    # ========================================================
    if result["success"]:

        messages.success(
            request,
            "Review deleted successfully."
        )

    else:

        messages.error(
            request,
            result["error"]
        )

    # ========================================================
    # RETURN
    # ========================================================
    return sid_redirect(
        "my_reviews",
        sid,
    )

def owner_reviews(request):

    print("=" * 70)
    print("OWNER REVIEWS VIEW")
    print("=" * 70)

    # ==========================================================
    # TAB SESSION
    # ==========================================================

    tab_session, sid = require_tab_session(request)

    print("SID:", sid)
    print("TAB SESSION:", tab_session)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ==========================================================
    # TOKEN
    # ==========================================================

    token = tab_session.get("access_token")
    role = tab_session.get("role")

    print("ROLE:", role)
    print("TOKEN EXISTS:", bool(token))

    if not token:
        return redirect(
            f"/login/?sid={sid}"
        )

    # ==========================================================
    # OWNER CHECK
    # ==========================================================

    if role != "owner":
        return redirect(
            f"/?sid={sid}"
        )

    # ==========================================================
    # GET OWNER VEHICLES
    # ==========================================================

    vehicle_result = get_my_vehicles(token)

    print("=" * 70)
    print("OWNER VEHICLES RESULT:")
    print(vehicle_result)
    print("=" * 70)

    vehicles = []

    if (
        vehicle_result
        and vehicle_result.get("success")
    ):

        vehicles = vehicle_result.get(
            "data",
            []
        )

    # ==========================================================
    # GET REVIEWS
    # ==========================================================

    reviews = []

    total_rating = 0

    for vehicle in vehicles:

        vehicle_id = vehicle.get("id")

        if not vehicle_id:
            continue

        print(
            "GETTING REVIEWS FOR VEHICLE:",
            vehicle_id
        )

        review_result = get_vehicle_reviews(
            vehicle_id
        )

        print(
            "REVIEW RESULT:",
            review_result
        )

        if (
            review_result
            and review_result.get("success")
        ):

            review_data = review_result.get(
                "data",
                {}
            )

            vehicle_reviews = review_data.get(
                "reviews",
                []
            )

            for review in vehicle_reviews:

                # Add vehicle information
                # so template knows which
                # vehicle received the review.

                review["vehicle_brand"] = vehicle.get(
                    "brand",
                    ""
                )

                review["vehicle_model"] = vehicle.get(
                    "model",
                    ""
                )

                reviews.append(review)

                try:

                    total_rating += float(
                        review.get(
                            "rating",
                            0
                        )
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    pass

    # ==========================================================
    # CALCULATE STATISTICS
    # ==========================================================

    total_reviews = len(reviews)

    if total_reviews > 0:

        average_rating = round(
            total_rating / total_reviews,
            1
        )

    else:

        average_rating = 0

    print("=" * 70)
    print("TOTAL REVIEWS:", total_reviews)
    print("AVERAGE RATING:", average_rating)
    print("REVIEWS:", reviews)
    print("=" * 70)

    # ==========================================================
    # RENDER
    # ==========================================================

    return render(
        request,
        "owner/reviews.html",
        {
            "reviews": reviews,
            "total_reviews": total_reviews,
            "average_rating": average_rating,
            "vehicles": vehicles,
            "sid": sid,
        }
    )

def customer_documents(request):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    # ========================================================
    # NOT LOGGED IN
    # ========================================================
    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET USER DATA
    # ========================================================
    token = tab_session.get("access_token")
    role = tab_session.get("role")

    # ========================================================
    # TOKEN CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # CUSTOMER CHECK
    # ========================================================
    if role != "customer":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # HANDLE POST
    # ========================================================
    if request.method == "POST":

        action = request.POST.get(
            "action"
        )

        print(
            "ACTION =",
            action,
        )

        # ====================================================
        # UPLOAD
        # ====================================================
        if action == "upload":

            aadhaar = request.FILES.get(
                "aadhaar"
            )

            driving_license = request.FILES.get(
                "driving_license"
            )

            if not aadhaar or not driving_license:

                messages.error(
                    request,
                    "Please upload both documents."
                )

                return sid_redirect(
                    "customer_documents",
                    sid,
                )

            response = upload_documents(
                token,
                aadhaar,
                driving_license,
            )

            print(
                "DOCUMENT UPLOAD RESPONSE:",
                response,
            )

            if response.get("success"):

                messages.success(
                    request,
                    "Documents uploaded successfully."
                )

            else:

                messages.error(
                    request,
                    response.get(
                        "detail",
                        "Upload failed.",
                    ),
                )

            return sid_redirect(
                "customer_documents",
                sid,
            )

        # ====================================================
        # UPDATE
        # ====================================================
        elif action == "update":

            aadhaar = request.FILES.get(
                "aadhaar"
            )

            driving_license = request.FILES.get(
                "driving_license"
            )

            if not aadhaar or not driving_license:

                messages.error(
                    request,
                    "Please upload both documents."
                )

                return sid_redirect(
                    "customer_documents",
                    sid,
                )

            response = update_documents(
                token,
                aadhaar,
                driving_license,
            )

            print(
                "DOCUMENT UPDATE RESPONSE:",
                response,
            )

            if response.get("success"):

                messages.success(
                    request,
                    "Documents updated successfully."
                )

            else:

                messages.error(
                    request,
                    response.get(
                        "detail",
                        "Update failed.",
                    ),
                )

            return sid_redirect(
                "customer_documents",
                sid,
            )

        # ====================================================
        # DELETE
        # ====================================================
        elif action == "delete":

            response = delete_documents(
                token
            )

            print(
                "DOCUMENT DELETE RESPONSE:",
                response,
            )

            if response.get("success"):

                messages.success(
                    request,
                    "Documents deleted successfully."
                )

            else:

                messages.error(
                    request,
                    response.get(
                        "detail",
                        "Delete failed.",
                    ),
                )

            return sid_redirect(
                "customer_documents",
                sid,
            )

    # ========================================================
    # GET CUSTOMER DOCUMENTS
    # ========================================================
    document = None

    result = get_my_documents(
        token
    )

    print(
        "MY DOCUMENT RESULT:",
        result,
    )

    if result.get("success"):

        document = result.get(
            "data"
        )

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "customer/documents.html",
        {
            "document": document,
            "sid": sid,
        },
    )


def admin_booking_details(
    request,
    booking_id,
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET TOKEN
    # ========================================================
    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # ========================================================
    # AUTH CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET BOOKING
    # ========================================================
    result = get_admin_booking_details(
        token,
        booking_id,
    )

    if not result["success"]:

        messages.error(
            request,
            "Booking not found."
        )

        return sid_redirect(
            "admin_bookings",
            sid,
        )

    # ========================================================
    # RENDER
    # ========================================================
    return render(
        request,
        "dashboard/booking_details.html",
        {
            "booking": result["data"],
            "sid": sid,
        },
    )


def admin_update_booking_status(
    request,
    booking_id,
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # ========================================================
    # AUTH CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # UPDATE
    # ========================================================
    if request.method == "POST":

        status = request.POST.get(
            "status"
        )

        result = update_admin_booking_status(
            token,
            booking_id,
            status,
        )

        if result["success"]:

            messages.success(
                request,
                "Booking updated successfully."
            )

        else:

            messages.error(
                request,
                "Unable to update booking."
            )

    # ========================================================
    # RETURN
    # ========================================================
    return sid_redirect(
        "admin_booking_details",
        sid,
        booking_id=booking_id,
    )


def admin_delete_booking(
    request,
    booking_id,
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # ========================================================
    # AUTH CHECK
    # ========================================================
    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    if role != "admin":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # DELETE
    # ========================================================
    result = delete_admin_booking(
        token,
        booking_id,
    )

    if result["success"]:

        messages.success(
            request,
            "Booking deleted successfully."
        )

    else:

        messages.error(
            request,
            "Unable to delete booking."
        )

    # ========================================================
    # RETURN
    # ========================================================
    return sid_redirect(
        "admin_bookings",
        sid,
    )



@admin_required
def admin_analytics(request):

    tab_session, sid = require_tab_session(request)

    if not tab_session:
        return sid_redirect(
            "login",
            sid,
        )

    token = tab_session.get("access_token")

    if not token:
        return sid_redirect(
            "login",
            sid,
        )

    result = get_admin_dashboard(token)

    if not result["success"]:

        messages.error(
            request,
            "Unable to load analytics."
        )

        return render(
            request,
            "dashboard/analytics.html",
            {
                "stats": {},
                "sid": sid,
                "analytics_error": True,
            },
        )

    return render(
        request,
        "dashboard/analytics.html",
        {
            "stats": result["data"],
            "sid": sid,
            "analytics_error": False,
        },
    )


def change_location(request):

    sid = request.GET.get("sid")

    if not sid:
        sid = request.POST.get("sid")

    if not sid:
        return redirect("login")


    city = request.GET.get("city")

    if not city:
        city = request.POST.get("city")

    if not city:
        return redirect(
            f"/?sid={sid}"
        )


    from .tab_auth import (
        get_tab_session,
        update_tab_city,
    )

    tab_session = get_tab_session(sid)

    if not tab_session:
        return redirect(
            f"/login/?sid={sid}"
        )


    # Save city specifically for this tab

    success = update_tab_city(
        sid,
        city.strip()
    )

    if not success:
        return redirect(
            f"/login/?sid={sid}"
        )


    return redirect(
        f"/?sid={sid}"
    )


def owner_profile(
    request,
    owner_id,
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================
    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    token = tab_session.get(
        "access_token"
    )

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET OWNER GARAGE / PROFILE
    # ========================================================
    garage = get_owner_garage(
        token,
        owner_id,
    )

    print(
        "OWNER PROFILE RESPONSE:",
        garage,
    )

    if not garage.get("success"):

        messages.error(
            request,
            "Unable to load owner profile."
        )

        return sid_redirect(
            "home",
            sid,
        )

    data = garage.get(
        "data",
        {}
    )

    owner = data.get(
        "owner"
    )

    vehicles = data.get(
        "vehicles",
        []
    )

    if not owner:

        messages.error(
            request,
            "Owner profile not found."
        )

        return sid_redirect(
            "home",
            sid,
        )

    return render(
        request,
        "owner/profile.html",
        {
            "owner": owner,
            "vehicles": vehicles,
            "sid": sid,
        },
    )

def my_owner_profile(request):

    # ==========================================================
    # GET TAB SESSION
    # ==========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ==========================================================
    # AUTH DATA
    # ==========================================================

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    owner_id = tab_session.get(
        "user_id"
    )

    # ==========================================================
    # AUTH CHECK
    # ==========================================================

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    if role != "owner":

        return sid_redirect(
            "home",
            sid,
        )

    if not owner_id:

        messages.error(
            request,
            "Owner ID not found."
        )

        return sid_redirect(
            "home",
            sid,
        )

    # ==========================================================
    # GET OWNER GARAGE
    # ==========================================================

    result = get_owner_garage(
        owner_id
    )

    print("=" * 70)
    print("MY OWNER PROFILE")
    print("OWNER ID:", owner_id)
    print("RESULT:", result)
    print("=" * 70)

    # ==========================================================
    # API ERROR
    # ==========================================================

    if not result.get("success"):

        messages.error(
            request,
            result.get(
                "error",
                "Unable to load owner profile."
            )
        )

        return sid_redirect(
            "home",
            sid,
        )

    # ==========================================================
    # GET DATA
    # ==========================================================

    data = result.get(
        "data",
        {}
    )

    owner = data.get(
        "owner"
    )

    vehicles = data.get(
        "vehicles",
        []
    )

    # ==========================================================
    # OWNER NOT FOUND
    # ==========================================================

    if not owner:

        messages.error(
            request,
            "Owner profile not found."
        )

        return sid_redirect(
            "home",
            sid,
        )

    # ==========================================================
    # RENDER OWNER PROFILE
    # ==========================================================

    return render(
        request,
        "owner/profile.html",
        {
            "owner": owner,
            "vehicles": vehicles,
            "is_owner": True,
            "sid": sid,
        },
    )

def edit_vehicle(
    request,
    vehicle_id,
):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ========================================================
    # GET AUTH DATA FROM THIS TAB
    # ========================================================

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    current_user_id = tab_session.get(
        "user_id"
    )

    # ========================================================
    # AUTH CHECK
    # ========================================================

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    if role != "owner":

        return sid_redirect(
            "home",
            sid,
        )

    # ========================================================
    # GET VEHICLE
    # ========================================================

    vehicle = get_vehicle(
        vehicle_id
    )

    if not vehicle:

        messages.error(
            request,
            "Vehicle not found."
        )

        return sid_redirect(
            "owner_dashboard",
            sid,
        )

    # ========================================================
    # CHECK VEHICLE OWNER
    # ========================================================

    if vehicle.get("owner_id") != current_user_id:

        messages.error(
            request,
            "You are not allowed to edit this vehicle."
        )

        return sid_redirect(
            "owner_vehicles",
            sid,
        )

    # ========================================================
    # UPDATE VEHICLE
    # ========================================================

    if request.method == "POST":

        try:

            vehicle_data = {

                "brand": request.POST.get(
                    "brand"
                ),

                "model": request.POST.get(
                    "model"
                ),

                "year": int(
                    request.POST.get(
                        "year"
                    )
                ),

                "fuel_type": request.POST.get(
                    "fuel_type"
                ),

                "transmission": request.POST.get(
                    "transmission"
                ),

                "seating_capacity": int(
                    request.POST.get(
                        "seating_capacity"
                    )
                ),

                "mileage": float(
                    request.POST.get(
                        "mileage"
                    )
                ),

                "rental_price": float(
                    request.POST.get(
                        "rental_price"
                    )
                ),

                "location": request.POST.get(
                    "location"
                ),

                "description": request.POST.get(
                    "description"
                ),

                "availability": (
                    request.POST.get(
                        "availability"
                    ) == "true"
                ),
            }

        except (
            ValueError,
            TypeError
        ):

            return render(
                request,
                "owner/edit_vehicle.html",
                {
                    "vehicle": vehicle,
                    "sid": sid,
                    "error": (
                        "Please enter valid "
                        "vehicle information."
                    ),
                },
            )

        # ====================================================
        # CALL FASTAPI UPDATE
        # ====================================================

        result = update_vehicle_api(
            vehicle_id,
            vehicle_data,
            token,
        )

        # ====================================================
        # UPDATE SUCCESS
        # ====================================================

        if result.get("success"):

            messages.success(
                request,
                "Vehicle updated successfully."
            )

            return sid_redirect(
                "owner_dashboard",
                sid,
            )

        # ====================================================
        # UPDATE FAILED
        # ====================================================

        messages.error(
            request,
            result.get(
                "error",
                "Unable to update vehicle."
            ),
        )

    # ========================================================
    # RENDER EDIT PAGE
    # ========================================================

    return render(
        request,
        "owner/edit_vehicle.html",
        {
            "vehicle": vehicle,
            "sid": sid,
        },
    )


def edit_owner_profile(request):

    # ==========================================================
    # GET TAB SESSION
    # ==========================================================

    tab_session, sid = require_tab_session(request)

    if not tab_session:

        return sid_redirect(
            "login",
            sid,
        )

    # ==========================================================
    # AUTH DATA
    # ==========================================================

    token = tab_session.get(
        "access_token"
    )

    role = tab_session.get(
        "role"
    )

    # ==========================================================
    # AUTH CHECK
    # ==========================================================

    if not token:

        return sid_redirect(
            "login",
            sid,
        )

    if role != "owner":

        return sid_redirect(
            "home",
            sid,
        )

    # ==========================================================
    # GET CURRENT USER
    # ==========================================================

    result = get_current_user(
        token
    )

    print("=" * 70)
    print("EDIT OWNER PROFILE")
    print("CURRENT USER:", result)
    print("=" * 70)

    if not result.get("success"):

        messages.error(
            request,
            "Unable to load owner profile."
        )

        return sid_redirect(
            "my_owner_profile",
            sid,
        )

    owner = result.get(
        "data"
    )

    # ==========================================================
    # POST = UPDATE
    # ==========================================================

    if request.method == "POST":

        result = update_owner_profile(
            token,
            request.POST,
            request.FILES,
        )

        print("=" * 70)
        print("PROFILE UPDATE RESULT:")
        print(result)
        print("=" * 70)

        # ======================================================
        # SUCCESS
        # ======================================================

        if result.get("success"):

            messages.success(
                request,
                "Profile updated successfully."
            )

            return sid_redirect(
                "my_owner_profile",
                sid,
            )

        # ======================================================
        # ERROR
        # ======================================================

        messages.error(
            request,
            result.get(
                "error",
                "Unable to update profile."
            ),
        )

    # ==========================================================
    # RENDER EDIT PAGE
    # ==========================================================

    return render(
        request,
        "owner/edit_profile.html",
        {
            "owner": owner,
            "sid": sid,
        },
    )


def get_my_owner_profile(token):

    try:

        response = requests.get(
            f"{FASTAPI_URL}/owners/me",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=10,
        )

        if response.status_code == 200:

            return {
                "success": True,
                "data": response.json(),
            }

        return {
            "success": False,
            "error": response.text,
        }

    except requests.RequestException as e:

        return {
            "success": False,
            "error": str(e),
        }


def owner_garage(request, owner_id):

    # ========================================================
    # GET TAB SESSION
    # ========================================================

    tab_session, sid = require_tab_session(request)


    # ========================================================
    # IF NO TAB SESSION
    # ========================================================

    if not tab_session:

        if not sid:
            sid = create_tab_session()

        return sid_redirect(
            "login",
            sid,
        )


    # ========================================================
    # GET GARAGE
    # ========================================================

    garage = get_owner_garage(owner_id)


    if not garage or not garage.get("success"):

        messages.error(
            request,
            "Garage not found."
        )

        return sid_redirect(
            "home",
            sid,
        )


    # ========================================================
    # GET GARAGE DATA
    # ========================================================

    data = garage.get(
        "data",
        {}
    )

    owner = data.get(
        "owner"
    )

    vehicles = data.get(
        "vehicles",
        []
    )


    # ========================================================
    # OWNER NOT FOUND
    # ========================================================

    if not owner:

        messages.error(
            request,
            "Garage owner not found."
        )

        return sid_redirect(
            "home",
            sid,
        )


    # ========================================================
    # CHECK CURRENT OWNER
    # ========================================================

    is_owner = False

    if tab_session.get("role") == "owner":

        current_user_id = (
            tab_session.get("user_id")
            or tab_session.get("id")
        )

        is_owner = (
            str(current_user_id)
            == str(owner_id)
        )


    # ========================================================
    # RENDER
    # ========================================================

    return render(
        request,
        "customer/owner_profile.html",
        {
            "owner": owner,
            "vehicles": vehicles,
            "is_owner": is_owner,
            "sid": sid,
            "tab_session": tab_session,
        },
    )


def update_admin_vehicle_api(token, vehicle_id, data):

    try:

        response = requests.put(
            f"{FASTAPI_URL}/admin/vehicles/{vehicle_id}",
            json=data,
            headers={
                "Authorization": f"Bearer {token}"
            },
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