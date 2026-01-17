import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Address
from app.schemas import (
    AddressCreate,
    AddressUpdate,
    AddressResponse,
    DistanceQuery,
    AddressDistanceResponse
)
from app.utils import calculate_distance_km

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/addresses", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
async def create_address(address: AddressCreate, db: Session = Depends(get_db)):
    """Create a new address"""
    try:
        db_address = Address(**address.dict())
        db.add(db_address)
        db.commit()
        db.refresh(db_address)
        logger.info(f"Created address ID: {db_address.id}")
        return db_address
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating address: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create address: {str(e)}"
        )

@router.get("/addresses", response_model=List[AddressResponse])
async def get_all_addresses(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get all addresses with pagination"""
    addresses = db.query(Address).offset(skip).limit(limit).all()
    return addresses

@router.get("/addresses/{address_id}", response_model=AddressResponse)
async def get_address(address_id: int, db: Session = Depends(get_db)):
    """Get address by ID"""
    address = db.query(Address).filter(Address.id == address_id).first()
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )
    return address

@router.put("/addresses/{address_id}", response_model=AddressResponse)
async def update_address(
    address_id: int,
    address_update: AddressUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing address"""
    db_address = db.query(Address).filter(Address.id == address_id).first()
    if not db_address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )
    
    update_data = address_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_address, field, value)
    
    db.commit()
    db.refresh(db_address)
    return db_address

@router.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_address(address_id: int, db: Session = Depends(get_db)):
    """Delete an address"""
    db_address = db.query(Address).filter(Address.id == address_id).first()
    if not db_address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )
    
    db.delete(db_address)
    db.commit()
    return None

@router.post("/addresses/search/distance", response_model=List[AddressDistanceResponse])
async def search_addresses_by_distance(query: DistanceQuery, db: Session = Depends(get_db)):
    """Search addresses within a distance from given coordinates"""
    all_addresses = db.query(Address).all()
    results = []
    
    for address in all_addresses:
        distance = calculate_distance_km(
            query.latitude,
            query.longitude,
            address.latitude,
            address.longitude
        )
        
        if distance <= query.distance_km:
            address_response = AddressResponse.model_validate(address)
            address_dict = address_response.model_dump()
            address_dict['distance_km'] = round(distance, 2)
            results.append(AddressDistanceResponse(**address_dict))
    
    results.sort(key=lambda x: x.distance_km)
    return results

@router.get("/addresses/search/distance", response_model=List[AddressDistanceResponse])
async def search_addresses_by_distance_get(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    distance_km: float = Query(..., gt=0),
    db: Session = Depends(get_db)
):
    """Search addresses within a distance from given coordinates (GET method)"""
    query = DistanceQuery(latitude=latitude, longitude=longitude, distance_km=distance_km)
    return await search_addresses_by_distance(query, db)
