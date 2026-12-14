"""Abstract provider interfaces for modular railway data integration."""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session


class TrainScheduleProvider(ABC):
    @abstractmethod
    def get_train_schedule(self, db: Session, train_number: str) -> Optional[Dict[str, Any]]:
        pass


class TrainBetweenStationsProvider(ABC):
    @abstractmethod
    def find_trains(self, db: Session, origin: str, destination: str) -> List[Dict[str, Any]]:
        pass


class SeatAvailabilityProvider(ABC):
    @abstractmethod
    def get_availability(
        self, db: Session, train_number: str, from_code: str, to_code: str, journey_date: str, class_code: str
    ) -> Dict[str, Any]:
        pass


class FareProvider(ABC):
    @abstractmethod
    def get_fare(
        self, db: Session, train_number: str, from_code: str, to_code: str, class_code: str, distance_km: float
    ) -> Dict[str, Any]:
        pass


class TrainRunningStatusProvider(ABC):
    @abstractmethod
    def get_live_status(self, train_number: str, journey_date: str) -> Dict[str, Any]:
        pass


class HistoricalDelayProvider(ABC):
    @abstractmethod
    def get_historical_delays(self, db: Session, train_number: str) -> List[Dict[str, Any]]:
        pass


class TatkalAvailabilityProvider(ABC):
    @abstractmethod
    def get_tatkal_status(self, db: Session, train_number: str, class_code: str) -> Dict[str, Any]:
        pass
