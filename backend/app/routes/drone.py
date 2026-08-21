from typing import List, Optional
from fastapi import APIRouter, Depends, status, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.drone import (
    DroneVerificationRequest,
    DroneVerificationResponse,
    DroneImageResponse,
    DroneUploadResponse,
    DroneAnalysisEndpointResult,
    DroneAnalysisResult,
    DroneComparisonResult
)
from app.services.drone_service import (
    request_drone_verification,
    get_drone_verification_status,
    upload_drone_image,
    analyze_drone_image_endpoint,
    get_claim_drone_images,
    process_drone_image,
    get_drone_evidence
)
from app.services.drone_comparison_service import compare_satellite_and_drone_evidence

router = APIRouter(prefix="/claims/{claim_id}/drone", tags=["Drone Verification & Evidence"])

@router.post("/request", response_model=DroneVerificationResponse, status_code=status.HTTP_201_CREATED)
def request_drone_verification_endpoint(
    claim_id: str,
    req: DroneVerificationRequest,
    db: Session = Depends(get_db)
):
    return request_drone_verification(db, claim_id, req)

@router.get("", response_model=DroneVerificationResponse)
def get_drone_verification_status_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return get_drone_verification_status(db, claim_id)

@router.post("", response_model=DroneUploadResponse, status_code=status.HTTP_200_OK)
def upload_drone_image_endpoint(
    claim_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    return upload_drone_image(db, claim_id, file)

@router.post("/{drone_id}/analysis", response_model=DroneAnalysisEndpointResult, status_code=status.HTTP_200_OK)
def analyze_drone_image_route(
    claim_id: str,
    drone_id: str,
    db: Session = Depends(get_db)
):
    return analyze_drone_image_endpoint(db, claim_id, drone_id)

@router.post("/upload", response_model=DroneImageResponse, status_code=status.HTTP_201_CREATED)
def upload_drone_image_legacy(
    claim_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    up_res = upload_drone_image(db, claim_id, file)
    return DroneImageResponse(
        id=1,
        droneId=up_res.droneId,
        claimId=claim_id,
        filename=up_res.filename,
        fileType="JPG",
        fileSize=100
    )

@router.get("/images", response_model=List[DroneImageResponse])
def get_drone_images_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return get_claim_drone_images(db, claim_id)

@router.post("/process/{image_id}", response_model=DroneAnalysisResult, status_code=status.HTTP_200_OK)
def process_drone_image_endpoint(claim_id: str, image_id: int, db: Session = Depends(get_db)):
    return process_drone_image(db, claim_id, image_id)

@router.get("/evidence", response_model=Optional[DroneAnalysisResult])
def get_drone_evidence_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return get_drone_evidence(db, claim_id)

@router.post("/compare", response_model=DroneComparisonResult, status_code=status.HTTP_200_OK)
def compare_satellite_and_drone_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return compare_satellite_and_drone_evidence(db, claim_id)
