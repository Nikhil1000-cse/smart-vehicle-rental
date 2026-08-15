from django.urls import path
from . import views


urlpatterns = [

    # =========================================================
    # PUBLIC
    # =========================================================

    path(
        "",
        views.home,
        name="home",
    ),

    path(
        "login/",
        views.login,
        name="login",
    ),

    path(
        "logout/",
        views.logout,
        name="logout",
    ),

    path(
        "register/",
        views.register,
        name="register",
    ),


    # =========================================================
    # DASHBOARDS
    # =========================================================

    path(
        "customer/dashboard/",
        views.customer_dashboard,
        name="customer_dashboard",
    ),

    path(
        "owner/dashboard/",
        views.owner_dashboard,
        name="owner_dashboard",
    ),

    path(
        "admin/dashboard/",
        views.admin_dashboard,
        name="admin_dashboard",
    ),


    # =========================================================
    # CUSTOMER VEHICLES
    # =========================================================

    path(
        "vehicles/",
        views.vehicles,
        name="vehicles",
    ),

    path(
        "vehicle/<str:vehicle_id>/",
        views.vehicle_details,
        name="vehicle_details",
    ),

    path(
        "vehicle/<str:vehicle_id>/book/",
        views.book_vehicle,
        name="book_vehicle",
    ),


    # =========================================================
    # CUSTOMER BOOKINGS
    # =========================================================

    path(
        "customer/bookings/",
        views.my_bookings,
        name="my_bookings",
    ),

    path(
    "customer/bookings/<str:booking_id>/cancel/",
    views.cancel_booking,
    name="cancel_booking",
    ),

    path(
        "customer/bookings/<str:booking_id>/pay/",
        views.pay_booking,
        name="pay_booking",
    ),

    path(
        "customer/bookings/<str:booking_id>/review/",
        views.write_review,
        name="write_review",
    ),


    # =========================================================
    # CUSTOMER PAYMENTS
    # =========================================================

    path(
        "payments/",
        views.my_payments,
        name="my_payments",
    ),

    path(
        "payments/<str:payment_id>/success/",
        views.payment_success,
        name="payment_success",
    ),


    # =========================================================
    # OWNER BOOKINGS
    # =========================================================

    path(
        "owner/bookings/",
        views.owner_bookings,
        name="owner_bookings",
    ),

    path(
        "owner/bookings/<str:booking_id>/accept/",
        views.accept_booking,
        name="accept_booking",
    ),

    path(
        "owner/bookings/<str:booking_id>/reject/",
        views.reject_booking,
        name="reject_booking",
    ),

    path(
        "owner/bookings/<str:booking_id>/start/",
        views.start_trip,
        name="start_trip",
    ),

    path(
        "owner/bookings/<str:booking_id>/complete/",
        views.complete_trip,
        name="complete_trip",
    ),


    # =========================================================
    # OWNER VEHICLES
    # =========================================================

    path(
        "owner/vehicles/",
        views.owner_vehicles,
        name="owner_vehicles",
    ),

    path(
        "owner/vehicles/add/",
        views.add_vehicle,
        name="add_vehicle",
    ),

    path(
        "owner/vehicles/<str:vehicle_id>/edit/",
        views.edit_vehicle,
        name="edit_vehicle",
    ),

    path(
        "owner/vehicles/<str:vehicle_id>/delete/",
        views.delete_vehicle,
        name="delete_vehicle",
    ),

    path(
        "owner/payments/",
        views.owner_payments,
        name="owner_payments",
    ),


    # =========================================================
    # VEHICLE IMAGES
    # =========================================================

    path(
        "owner/vehicles/<str:vehicle_id>/images/",
        views.manage_vehicle_images,
        name="manage_vehicle_images",
    ),

    path(
        "owner/vehicles/<str:vehicle_id>/images/delete/",
        views.delete_vehicle_image_view,
        name="delete_vehicle_image",
    ),


    # =========================================================
    # CUSTOMER REVIEWS
    # =========================================================

    path(
        "customer/reviews/",
        views.my_reviews,
        name="my_reviews",
    ),

    path(
        "customer/reviews/<str:review_id>/edit/",
        views.edit_review,
        name="edit_review",
    ),

    path(
        "customer/reviews/<str:review_id>/delete/",
        views.delete_review,
        name="delete_review",
    ),


    # =========================================================
    # OWNER REVIEWS
    # =========================================================

    path(
        "owner/reviews/",
        views.owner_reviews,
        name="owner_reviews",
    ),


    # =========================================================
    # ADMIN USERS
    # =========================================================

    path(
        "admin/users/",
        views.admin_users,
        name="admin_users",
    ),

    path(
        "admin/users/<str:user_id>/delete/",
        views.delete_admin_user,
        name="delete_admin_user",
    ),

    path(
        "admin/users/<str:user_id>/",
        views.admin_user_details,
        name="admin_user_details",
    ),


    # =========================================================
    # ADMIN VEHICLES
    # =========================================================

    path(
        "admin/vehicles/",
        views.admin_vehicles,
        name="admin_vehicles",
    ),

    path(
        "admin/vehicles/<str:vehicle_id>/",
        views.admin_vehicle_details,
        name="admin_vehicle_details",
    ),

    path(
        "admin/vehicles/<str:vehicle_id>/delete/",
        views.delete_admin_vehicle,
        name="delete_admin_vehicle",
    ),


    # =========================================================
    # ADMIN BOOKINGS
    # =========================================================

    path(
        "admin/bookings/",
        views.admin_bookings,
        name="admin_bookings",
    ),

    path(
        "admin/bookings/<str:booking_id>/",
        views.admin_booking_details,
        name="admin_booking_details",
    ),

    path(
        "admin/bookings/<str:booking_id>/update/",
        views.admin_update_booking_status,
        name="admin_update_booking_status",
    ),

    path(
        "admin/bookings/<str:booking_id>/delete/",
        views.admin_delete_booking,
        name="admin_delete_booking",
    ),


    # =========================================================
    # ADMIN PAYMENTS
    # =========================================================

    path(
        "admin/payments/",
        views.admin_payments,
        name="admin_payments",
    ),

    path(
        "admin/payments/<str:payment_id>/",
        views.admin_payment_details,
        name="admin_payment_details",
    ),

    path(
        "admin/payments/<str:payment_id>/approve-refund/",
        views.admin_approve_refund,
        name="admin_approve_refund",
    ),

    path(
        "admin/payments/<str:payment_id>/delete/",
        views.admin_delete_payment,
        name="admin_delete_payment",
    ),


    # =========================================================
    # ADMIN ANALYTICS
    # =========================================================

    path(
        "admin/analytics/",
        views.admin_analytics,
        name="admin_analytics",
    ),

# ============================================================
# NOTIFICATIONS
# ============================================================

path(
    "notifications/",
    views.notifications,
    name="notifications",
),

path(
    "notifications/read/<str:notification_id>/",
    views.notification_read,
    name="notification_read",
),

path(
    "notifications/read-all/",
    views.notification_read_all,
    name="notification_read_all",
),

path(
    "notifications/delete/<str:notification_id>/",
    views.notification_delete,
    name="notification_delete",
),

path(
    "notifications/popup-data/",
    views.notification_popup_data,
    name="notification_popup_data",
),

    # =========================================================
    # CUSTOMER DOCUMENTS
    # =========================================================

    path(
        "customer/documents/",
        views.customer_documents,
        name="customer_documents",
    ),


    # =========================================================
    # OWNER VERIFY CUSTOMER DOCUMENTS
    # =========================================================

    path(
    "owner/documents/<str:user_id>/",
    views.view_customer_documents,
    name="view_customer_documents",
    ),

    path(
    "owner/documents/verify/<str:user_id>/",
    views.verify_customer_documents_view,
    name="verify_customer_documents",
    ),



    # =========================================================
    # CHANGE LOCATION
    # =========================================================

    path(
        "change-location/",
        views.change_location,
        name="change_location",
    ),


    # =========================================================
    # OWNER PROFILE
    # ORDER IS IMPORTANT
    # =========================================================

    # Logged-in owner's profile
    path(
        "owner/profile/",
        views.my_owner_profile,
        name="my_owner_profile",
    ),

    # Edit owner's profile
    path(
        "owner/profile/edit/",
        views.edit_owner_profile,
        name="edit_owner_profile",
    ),

    # Public garage
    path(
        "garage/<str:owner_id>/",
        views.owner_garage,
        name="owner_garage",
    ),

    # Public owner profile
    path(
        "owner/<str:owner_id>/",
        views.owner_profile,
        name="owner_profile",
    ),
]