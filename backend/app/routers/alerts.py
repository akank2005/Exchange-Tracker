from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.post("/", response_model=schemas.AlertResponse)
def create_alert(
    alert: schemas.AlertCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Validate direction
    if alert.direction not in ["above", "below"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Direction must be 'above' or 'below'"
        )

    new_alert = models.Alert(
        user_id=current_user.id,
        pair=alert.pair,
        target_rate=alert.target_rate,
        direction=alert.direction,
        triggered=False
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    return new_alert

@router.get("/", response_model=list[schemas.AlertResponse])
def get_alerts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    alerts = (
        db.query(models.Alert)
        .filter(models.Alert.user_id == current_user.id)
        .all()
    )
    return alerts

@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    alert = (
        db.query(models.Alert)
        .filter(models.Alert.id == alert_id, models.Alert.user_id == current_user.id)
        .first()
    )
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    db.delete(alert)
    db.commit()

@router.post("/check", response_model=list[schemas.AlertResponse])
def check_alerts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Get latest rate for each pair
    alerts = (
        db.query(models.Alert)
        .filter(models.Alert.user_id == current_user.id, models.Alert.triggered == False)
        .all()
    )

    triggered = []
    for alert in alerts:
        latest_rate = (
            db.query(models.Rate)
            .filter(models.Rate.pair == alert.pair)
            .order_by(models.Rate.timestamp.desc())
            .first()
        )
        if not latest_rate:
            continue

        if alert.direction == "above" and latest_rate.rate >= alert.target_rate:
            alert.triggered = True
            triggered.append(alert)
        elif alert.direction == "below" and latest_rate.rate <= alert.target_rate:
            alert.triggered = True
            triggered.append(alert)

    db.commit()
    return triggered