from fastapi import (
    APIRouter,
    Depends,
    status,
    Query,
    HTTPException,
    Response,
    UploadFile,
    File,
)

from app.dependencies.auth_dependencies import get_current_user

from app.services.vehicle_service import (
    add_vehicle,
    get_my_vehicles,
    get_all_vehicles,
    advanced_search,
    get_vehicle_by_id,
    update_vehicle,
    delete_vehicle,
    upload_vehicle_images,
    delete_vehicle_image,
    get_owner_garage,
)

from app.schemas.vehicle_schemas import (
    VehicleCreate,
    VehicleResponse,
    VehicleUpdate,
)


# ============================================================
# VEHICLE ROUTER
# ============================================================

router = APIRouter(
    prefix="/vehicles",
    tags=["Vehicles"]
)


# ============================================================
# CREATE VEHICLE
# ============================================================

@router.post(
    "/",
    response_model=VehicleResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_vehicle(
    vehicle: VehicleCreate,
    current_user=Depends(get_current_user)
):
    return await add_vehicle(
        vehicle,
        current_user["id"]
    )


# ============================================================
# MY VEHICLES
# ============================================================

@router.get(
    "/my",
    response_model=list[VehicleResponse]
)
async def my_vehicles(
    current_user=Depends(get_current_user)
):
    return await get_my_vehicles(
        current_user["id"]
    )


# ============================================================
# ALL VEHICLES + FILTER
# ============================================================

@router.get("/")
async def all_vehicles(

    location: str | None = Query(
        default=None
    ),

    brand: str | None = Query(
        default=None
    ),

    fuel_type: str | None = Query(
        default=None
    ),

    transmission: str | None = Query(
        default=None
    ),

    min_price: float | None = Query(
        default=None
    ),

    max_price: float | None = Query(
        default=None
    ),

    current_user=Depends(get_current_user),
):

    # --------------------------------------------------------
    # NO FILTER
    # --------------------------------------------------------

    if not any([
        location,
        brand,
        fuel_type,
        transmission,
        min_price is not None,
        max_price is not None,
    ]):

        vehicles = await get_all_vehicles()

        return {
            "vehicles": vehicles
        }

    # --------------------------------------------------------
    # FILTER USING advanced_search
    # --------------------------------------------------------

    vehicles = await advanced_search(

        brand=brand,

        model=None,

        fuel_type=fuel_type,

        transmission=transmission,

        seating_capacity=None,

        min_price=min_price,

        max_price=max_price,

        location=location,
    )

    return {
        "vehicles": vehicles
    }


# ============================================================
# ADVANCED VEHICLE SEARCH
# ============================================================

@router.get("/search")
async def search_vehicle(

    brand: str | None = Query(
        default=None
    ),

    model: str | None = Query(
        default=None
    ),

    fuel_type: str | None = Query(
        default=None
    ),

    transmission: str | None = Query(
        default=None
    ),

    seating_capacity: int | None = Query(
        default=None
    ),

    min_price: float | None = Query(
        default=None
    ),

    max_price: float | None = Query(
        default=None
    ),

    location: str | None = Query(
        default=None
    ),
):

    return await advanced_search(

        brand=brand,

        model=model,

        fuel_type=fuel_type,

        transmission=transmission,

        seating_capacity=seating_capacity,

        min_price=min_price,

        max_price=max_price,

        location=location,
    )


# ============================================================
# OWNER GARAGE
# ============================================================

@router.get(
    "/garage/{owner_id}"
)
async def owner_garage(
    owner_id: str
):

    print(
        "OWNER ID RECEIVED =",
        owner_id
    )

    data = await get_owner_garage(
        owner_id
    )

    print(
        "OWNER GARAGE DATA =",
        data
    )

    if not data:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Owner not found."
        )

    return data


# ============================================================
# GET VEHICLE DETAILS
# ============================================================

@router.get(
    "/{vehicle_id}",
    response_model=VehicleResponse
)
async def vehicle_details(
    vehicle_id: str
):

    vehicle = await get_vehicle_by_id(
        vehicle_id
    )

    if vehicle is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    return vehicle


# ============================================================
# UPDATE VEHICLE
# ============================================================

@router.put(
    "/{vehicle_id}",
    response_model=VehicleResponse
)
async def edit_vehicle(

    vehicle_id: str,

    vehicle: VehicleUpdate,

    current_user=Depends(
        get_current_user
    )

):

    updated = await update_vehicle(

        vehicle_id,

        current_user["id"],

        vehicle
    )

    # --------------------------------------------------------
    # VEHICLE NOT FOUND
    # --------------------------------------------------------

    if updated is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    # --------------------------------------------------------
    # NOT OWNER
    # --------------------------------------------------------

    if updated == "forbidden":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update this vehicle"
        )

    return updated


# ============================================================
# DELETE VEHICLE
# ============================================================

@router.delete(
    "/{vehicle_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def remove_vehicle(

    vehicle_id: str,

    current_user=Depends(
        get_current_user
    )

):

    deleted = await delete_vehicle(

        vehicle_id,

        current_user["id"]
    )

    # --------------------------------------------------------
    # VEHICLE NOT FOUND
    # --------------------------------------------------------

    if deleted is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    # --------------------------------------------------------
    # NOT OWNER
    # --------------------------------------------------------

    if deleted == "forbidden":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete this vehicle"
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# ============================================================
# UPLOAD VEHICLE IMAGES
# ============================================================

@router.post(
    "/{vehicle_id}/images",
    response_model=VehicleResponse
)
async def upload_images(

    vehicle_id: str,

    files: list[UploadFile] = File(...),

    current_user=Depends(
        get_current_user
    ),
):

    vehicle = await upload_vehicle_images(

        vehicle_id,

        current_user["id"],

        files
    )

    # --------------------------------------------------------
    # VEHICLE NOT FOUND
    # --------------------------------------------------------

    if vehicle is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    # --------------------------------------------------------
    # NOT OWNER
    # --------------------------------------------------------

    if vehicle == "forbidden":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot upload images for this vehicle"
        )

    return vehicle


# ============================================================
# DELETE VEHICLE IMAGE
# ============================================================

@router.delete(
    "/{vehicle_id}/images",
    status_code=status.HTTP_200_OK
)
async def remove_vehicle_image(

    vehicle_id: str,

    image_path: str,

    current_user=Depends(
        get_current_user
    )

):

    result = await delete_vehicle_image(

        vehicle_id,

        current_user["id"],

        image_path
    )

    # --------------------------------------------------------
    # VEHICLE NOT FOUND
    # --------------------------------------------------------

    if result is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    # --------------------------------------------------------
    # NOT OWNER
    # --------------------------------------------------------

    if result == "forbidden":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete images from this vehicle"
        )

    # --------------------------------------------------------
    # IMAGE NOT FOUND
    # --------------------------------------------------------

    if result == "image_not_found":

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )

    return {
        "message": "Image deleted successfully"
    }