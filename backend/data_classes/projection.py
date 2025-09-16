from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from flask_restx import Namespace, fields
from typing import TYPE_CHECKING
from .base import Base

if TYPE_CHECKING:
    from .camera import Camera
    from .undistortion import Undistortion
    from .source_points import SourcePoints
    from .destination_points import DestinationPoints

projection_ns = Namespace("projection", description="Operations related to camera projections")

# Projection model for projection management
projection_model = projection_ns.model(
    "Projection",
    {
        "projection_id": fields.String(required=True, description="ID of the projection"),
        "projection_name": fields.String(required=True, description="Name of the projection"),
        "is_active": fields.Boolean(required=True, description="Whether this projection is currently active"),
        "undistortion": fields.Nested(projection_ns.model("UndistortionParams", {
            "x": fields.Float(required=True, description="Focal Point X"),
            "y": fields.Float(required=True, description="Focal Point Y"),
            "w": fields.Float(required=True, description="Focal Length Width"),
            "h": fields.Float(required=True, description="Focal Length Height"),
            "k1": fields.Float(required=True, description="K1 undistortion parameter"),
            "k2": fields.Float(required=True, description="K2 undistortion parameter"),
            "p1": fields.Float(required=True, description="P1 undistortion parameter"),
            "p2": fields.Float(required=True, description="P2 undistortion parameter"),
            "k3": fields.Float(required=True, description="K3 undistortion parameter"),
            "zoom": fields.Float(required=True, description="Zoom undistortion parameter")
        })),
        "source_points": fields.Raw(required=True, description="Source points for homography"),
        "destination_points": fields.Raw(required=True, description="Destination points for homography")
    }
)

# Projection class table definition
class Projection(Base):
    __tablename__ = "projections"

    # Table columns
    projection_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    camera_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("cameras.camera_id", ondelete="CASCADE"))
    projection_name: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[str] = mapped_column(default="")
    updated_at: Mapped[str] = mapped_column(default="")

    # Relationships
    camera: Mapped["Camera"] = relationship(back_populates="projections")
    undistortion: Mapped["Undistortion"] = relationship(back_populates="projection", cascade="delete", uselist=False)
    source_points: Mapped[list["SourcePoints"]] = relationship(back_populates="projection", cascade="delete")
    destination_points: Mapped[list["DestinationPoints"]] = relationship(back_populates="projection", cascade="delete")

    def __init__(self, camera_id: uuid.UUID, projection_name: str, is_active: bool = False):
        # Initialize fields
        self.camera_id = camera_id
        self.projection_name = projection_name
        self.is_active = is_active
        self.created_at = ""
        self.updated_at = ""

    def get_projection_data(self):
        """Return complete projection data including undistortion and homography points"""
        # Fetch undistortion parameters
        undistortion_params = {}
        if self.undistortion:
            undistortion_params = {
                "x": self.undistortion.x,
                "y": self.undistortion.y,
                "w": self.undistortion.w,
                "h": self.undistortion.h,
                "k1": self.undistortion.k1,
                "k2": self.undistortion.k2,
                "p1": self.undistortion.p1,
                "p2": self.undistortion.p2,
                "k3": self.undistortion.k3,
                "zoom": self.undistortion.zoom
            }

        # Fetch source points
        src_pts = {}
        for spt in self.source_points:
            src_pts[str(spt.index)] = {"x": spt.x, "y": spt.y}

        # Fetch destination points
        dst_pts = {}
        for dpt in self.destination_points:
            dst_pts[str(dpt.index)] = {"x": dpt.x, "y": dpt.y}

        return {
            "projection_id": str(self.projection_id),
            "projection_name": self.projection_name,
            "is_active": self.is_active,
            "undistortion": undistortion_params,
            "source_points": src_pts,
            "destination_points": dst_pts
        }

    def update_projection_name(self, new_name: str):
        """Update the projection name"""
        self.projection_name = new_name

    def set_active(self, active: bool):
        """Set the active status of this projection"""
        self.is_active = active

