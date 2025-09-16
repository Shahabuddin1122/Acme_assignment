from flask_restx import Resource, fields
from http import HTTPStatus
from data_classes.projection import projection_model, projection_ns
from database.session import start_session
from data_classes import Camera, Projection, Undistortion, SourcePoints, DestinationPoints
from flask import request
import uuid
from datetime import datetime


# Handles GET, POST, PUT, DELETE for camera projections
@projection_ns.route('/camera/<uuid:camera_id>/projections')
class CameraProjectionsRes(Resource):
    @projection_ns.response(HTTPStatus.OK, "Projections retrieved successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Camera not found")
    def get(self, camera_id):
        """Get all projections for a camera"""
        session_db = start_session()
        camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()
        
        if camera is None:
            session_db.close()
            return "Camera not found", HTTPStatus.NOT_FOUND
        
        # If no projections exist, create a default one for backward compatibility
        if not camera.projections:
            self._create_default_projection(session_db, camera)
        
        projections = camera.get_projections()
        session_db.close()
        return projections, HTTPStatus.OK
    
    def _create_default_projection(self, session_db, camera):
        """Create a default projection for backward compatibility"""
        # Create default projection
        default_projection = Projection(
            camera_id=camera.camera_id,
            projection_name="Default Projection",
            is_active=True
        )
        default_projection.created_at = datetime.now().isoformat()
        default_projection.updated_at = datetime.now().isoformat()
        
        session_db.add(default_projection)
        session_db.flush()  # Get the projection_id
        
        # Create default undistortion parameters
        default_undistortion = Undistortion(
            projection_id=default_projection.projection_id,
            x=50, y=50, w=50, h=50,
            k1=0, k2=0, p1=0, p2=0, k3=0, zoom=0
        )
        session_db.add(default_undistortion)
        
        # Create default source points
        default_src_points = [
            {"index": 1, "x": 0, "y": 0},
            {"index": 2, "x": 0, "y": 0},
            {"index": 3, "x": 0, "y": 0},
            {"index": 4, "x": 0, "y": 0}
        ]
        for pt_data in default_src_points:
            new_src_pt = SourcePoints(
                projection_id=default_projection.projection_id,
                index=pt_data["index"],
                x=pt_data["x"],
                y=pt_data["y"]
            )
            session_db.add(new_src_pt)
        
        # Create default destination points
        default_dst_points = [
            {"index": 1, "x": 0, "y": 0},
            {"index": 2, "x": 0, "y": 0},
            {"index": 3, "x": 0, "y": 0},
            {"index": 4, "x": 0, "y": 0}
        ]
        for pt_data in default_dst_points:
            new_dst_pt = DestinationPoints(
                projection_id=default_projection.projection_id,
                index=pt_data["index"],
                x=pt_data["x"],
                y=pt_data["y"]
            )
            session_db.add(new_dst_pt)
        
        session_db.commit()
        session_db.refresh(camera)

    @projection_ns.response(HTTPStatus.CREATED, "Projection created successfully")
    @projection_ns.response(HTTPStatus.BAD_REQUEST, "Invalid data provided")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Camera not found")
    @projection_ns.expect(projection_ns.model("CreateProjection", {
        "projection_name": fields.String(required=True, description="Name of the projection"),
        "copy_from_active": fields.Boolean(required=False, description="Copy data from active projection")
    }))
    def post(self, camera_id):
        """Create a new projection for a camera"""
        session_db = start_session()
        camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()
        
        if camera is None:
            session_db.close()
            return "Camera not found", HTTPStatus.NOT_FOUND
        
        data = request.get_json()
        projection_name = data.get('projection_name', f'Projection {len(camera.projections) + 1}')
        copy_from_active = data.get('copy_from_active', False)
        
        # Create new projection
        new_projection = Projection(
            camera_id=camera_id,
            projection_name=projection_name,
            is_active=False
        )
        new_projection.created_at = datetime.now().isoformat()
        new_projection.updated_at = datetime.now().isoformat()
        
        session_db.add(new_projection)
        session_db.flush()  # Get the projection_id
        
        # Copy data from active projection if requested
        if copy_from_active:
            active_projection = None
            for proj in camera.projections:
                if proj.is_active:
                    active_projection = proj
                    break
            
            if active_projection and active_projection.undistortion:
                # Copy undistortion parameters
                new_undistortion = Undistortion(
                    projection_id=new_projection.projection_id,
                    x=active_projection.undistortion.x,
                    y=active_projection.undistortion.y,
                    w=active_projection.undistortion.w,
                    h=active_projection.undistortion.h,
                    k1=active_projection.undistortion.k1,
                    k2=active_projection.undistortion.k2,
                    p1=active_projection.undistortion.p1,
                    p2=active_projection.undistortion.p2,
                    k3=active_projection.undistortion.k3,
                    zoom=active_projection.undistortion.zoom
                )
                session_db.add(new_undistortion)
                
                # Copy source points
                for src_pt in active_projection.source_points:
                    new_src_pt = SourcePoints(
                        projection_id=new_projection.projection_id,
                        index=src_pt.index,
                        x=src_pt.x,
                        y=src_pt.y
                    )
                    session_db.add(new_src_pt)
                
                # Copy destination points
                for dst_pt in active_projection.destination_points:
                    new_dst_pt = DestinationPoints(
                        projection_id=new_projection.projection_id,
                        index=dst_pt.index,
                        x=dst_pt.x,
                        y=dst_pt.y
                    )
                    session_db.add(new_dst_pt)
        else:
            # Create default undistortion parameters
            default_undistortion = Undistortion(
                projection_id=new_projection.projection_id,
                x=50, y=50, w=50, h=50,
                k1=0, k2=0, p1=0, p2=0, k3=0, zoom=0
            )
            session_db.add(default_undistortion)
            
            # Create default source points
            default_src_points = [
                {"index": 1, "x": 0, "y": 0},
                {"index": 2, "x": 0, "y": 0},
                {"index": 3, "x": 0, "y": 0},
                {"index": 4, "x": 0, "y": 0}
            ]
            for pt_data in default_src_points:
                new_src_pt = SourcePoints(
                    projection_id=new_projection.projection_id,
                    index=pt_data["index"],
                    x=pt_data["x"],
                    y=pt_data["y"]
                )
                session_db.add(new_src_pt)
            
            # Create default destination points
            default_dst_points = [
                {"index": 1, "x": 0, "y": 0},
                {"index": 2, "x": 0, "y": 0},
                {"index": 3, "x": 0, "y": 0},
                {"index": 4, "x": 0, "y": 0}
            ]
            for pt_data in default_dst_points:
                new_dst_pt = DestinationPoints(
                    projection_id=new_projection.projection_id,
                    index=pt_data["index"],
                    x=pt_data["x"],
                    y=pt_data["y"]
                )
                session_db.add(new_dst_pt)
        
        session_db.commit()
        
        # Get the projection_id before closing the session
        projection_id = str(new_projection.projection_id)
        session_db.close()
        
        return {"projection_id": projection_id}, HTTPStatus.CREATED


# Handles GET, PUT, DELETE for a specific projection
@projection_ns.route('/camera/<uuid:camera_id>/projections/<uuid:projection_id>')
class CameraProjectionRes(Resource):
    @projection_ns.response(HTTPStatus.OK, "Projection retrieved successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Projection not found")
    def get(self, camera_id, projection_id):
        """Get a specific projection"""
        session_db = start_session()
        projection: Projection = session_db.query(Projection).filter_by(
            camera_id=camera_id, 
            projection_id=projection_id
        ).first()
        
        if projection is None:
            session_db.close()
            return "Projection not found", HTTPStatus.NOT_FOUND
        
        projection_data = projection.get_projection_data()
        session_db.close()
        return projection_data, HTTPStatus.OK

    @projection_ns.response(HTTPStatus.OK, "Projection updated successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Projection not found")
    @projection_ns.expect(projection_ns.model("UpdateProjection", {
        "projection_name": fields.String(required=False, description="New name for the projection"),
        "is_active": fields.Boolean(required=False, description="Set as active projection")
    }))
    def put(self, camera_id, projection_id):
        """Update a projection"""
        session_db = start_session()
        projection: Projection = session_db.query(Projection).filter_by(
            camera_id=camera_id, 
            projection_id=projection_id
        ).first()
        
        if projection is None:
            session_db.close()
            return "Projection not found", HTTPStatus.NOT_FOUND
        
        data = request.get_json()
        
        if 'projection_name' in data:
            projection.update_projection_name(data['projection_name'])
        
        if 'is_active' in data and data['is_active']:
            # Deactivate all other projections for this camera
            camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()
            camera.set_active_projection(projection_id)
        
        projection.updated_at = datetime.now().isoformat()
        session_db.commit()
        session_db.close()
        
        return "Projection updated", HTTPStatus.OK

    @projection_ns.response(HTTPStatus.NO_CONTENT, "Projection deleted successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Projection not found")
    def delete(self, camera_id, projection_id):
        """Delete a projection"""
        session_db = start_session()
        projection: Projection = session_db.query(Projection).filter_by(
            camera_id=camera_id, 
            projection_id=projection_id
        ).first()
        
        if projection is None:
            session_db.close()
            return "Projection not found", HTTPStatus.NOT_FOUND
        
        session_db.delete(projection)
        session_db.commit()
        session_db.close()
        
        return "Projection deleted", HTTPStatus.NO_CONTENT


# Handles PUT for projection undistortion parameters
@projection_ns.route('/camera/<uuid:camera_id>/projections/<uuid:projection_id>/undistortion')
class ProjectionUndistortionRes(Resource):
    @projection_ns.response(HTTPStatus.OK, "Undistortion parameters updated successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Projection not found")
    def put(self, camera_id, projection_id):
        """Update undistortion parameters for a specific projection"""
        session_db = start_session()
        projection: Projection = session_db.query(Projection).filter_by(
            camera_id=camera_id, 
            projection_id=projection_id
        ).first()
        
        if projection is None:
            session_db.close()
            return "Projection not found", HTTPStatus.NOT_FOUND
        
        data = request.get_json()
        
        # Create or update undistortion parameters
        if projection.undistortion:
            projection.undistortion.update_undistortion_parameters(data)
        else:
            new_undistortion = Undistortion(
                projection_id=projection_id,
                x=data.get('x', 50),
                y=data.get('y', 50),
                w=data.get('w', 50),
                h=data.get('h', 50),
                k1=data.get('k1', 0),
                k2=data.get('k2', 0),
                p1=data.get('p1', 0),
                p2=data.get('p2', 0),
                k3=data.get('k3', 0),
                zoom=data.get('zoom', 0)
            )
            session_db.add(new_undistortion)
        
        projection.updated_at = datetime.now().isoformat()
        session_db.commit()
        session_db.close()
        
        return "Undistortion parameters updated", HTTPStatus.OK


# Handles PUT for projection homography points
@projection_ns.route('/camera/<uuid:camera_id>/projections/<uuid:projection_id>/homography')
class ProjectionHomographyRes(Resource):
    @projection_ns.response(HTTPStatus.OK, "Homography points updated successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Projection not found")
    def put(self, camera_id, projection_id):
        """Update homography points for a specific projection"""
        session_db = start_session()
        projection: Projection = session_db.query(Projection).filter_by(
            camera_id=camera_id, 
            projection_id=projection_id
        ).first()
        
        if projection is None:
            session_db.close()
            return "Projection not found", HTTPStatus.NOT_FOUND
        
        data = request.get_json()
        source_points_data = data[0]  # [source_points, destination_points]
        destination_points_data = data[1]
        
        # Update source points
        for src_pt in projection.source_points:
            if str(src_pt.index) in source_points_data:
                src_pt.update_point(source_points_data[str(src_pt.index)])
        
        # Update destination points
        for dst_pt in projection.destination_points:
            if str(dst_pt.index) in destination_points_data:
                dst_pt.update_point(destination_points_data[str(dst_pt.index)])
        
        projection.updated_at = datetime.now().isoformat()
        session_db.commit()
        session_db.close()
        
        return "Homography points updated", HTTPStatus.OK


# Handles PUT for switching active projection
@projection_ns.route('/camera/<uuid:camera_id>/projections/<uuid:projection_id>/activate')
class ProjectionActivateRes(Resource):
    @projection_ns.response(HTTPStatus.OK, "Projection activated successfully")
    @projection_ns.response(HTTPStatus.NOT_FOUND, "Projection not found")
    def put(self, camera_id, projection_id):
        """Activate a specific projection"""
        session_db = start_session()
        camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()
        
        if camera is None:
            session_db.close()
            return "Camera not found", HTTPStatus.NOT_FOUND
        
        # Find the projection
        projection = None
        for proj in camera.projections:
            if str(proj.projection_id) == str(projection_id):
                projection = proj
                break
        
        if projection is None:
            session_db.close()
            return "Projection not found", HTTPStatus.NOT_FOUND
        
        # Set this projection as active and deactivate all others
        camera.set_active_projection(projection_id)
        projection.updated_at = datetime.now().isoformat()
        
        session_db.commit()
        session_db.close()
        
        return "Projection activated", HTTPStatus.OK

