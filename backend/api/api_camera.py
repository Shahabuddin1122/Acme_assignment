from flask_restx import Resource
from data_classes import Camera
from data_classes.camera import camera_patch_model, camera_patch_parser, camera_ns
from database.session import start_session
from http import HTTPStatus


# Handles GET, PATCH and DELETE for one specific camera
@camera_ns.route('/camera/<uuid:camera_id>')
class CameraRes(Resource):
    @camera_ns.response(HTTPStatus.OK, "Camera config correctly updated", camera_patch_model)
    @camera_ns.response(HTTPStatus.UNAUTHORIZED, "Token is invalid")
    @camera_ns.response(HTTPStatus.BAD_REQUEST, "Missing required fields or fields have incorrect types")
    @camera_ns.response(HTTPStatus.UNPROCESSABLE_ENTITY, "Provided data is invalid")
    @camera_ns.response(HTTPStatus.LOCKED, "Camera config doesn't exist")
    @camera_ns.response(HTTPStatus.NOT_FOUND, "Camera config not found")
    @camera_ns.expect(camera_patch_parser)
    # Updates camera values of the currently selected camera
    def patch(self, camera_id):
        session_db = start_session()
        camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()
        args = camera_patch_parser.parse_args()

        camera.update_cam_config(args)

        session_db.commit()
        session_db.close()
        return "Camera updated", HTTPStatus.OK

    @camera_ns.response(HTTPStatus.NO_CONTENT, "Camera deleted", camera_patch_model)
    @camera_ns.response(HTTPStatus.UNAUTHORIZED, "Token is invalid")
    @camera_ns.response(HTTPStatus.BAD_REQUEST, "Missing fields or typed them incorrectly")
    @camera_ns.response(HTTPStatus.LOCKED, "Camera doesn't exist")
    @camera_ns.response(HTTPStatus.NOT_FOUND, "Camera not found")
    # Deleted currently selected camera
    def delete(self, camera_id):
        session_db = start_session()
        camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()
        session_db.delete(camera)
        session_db.commit()
        session_db.close()
        return "Camera deleted", HTTPStatus.NO_CONTENT

    @camera_ns.response(HTTPStatus.OK, "Camera config correctly loaded", camera_patch_model)
    @camera_ns.response(HTTPStatus.UNAUTHORIZED, "Token is invalid")
    @camera_ns.response(HTTPStatus.BAD_REQUEST, "Missing fields or typed them incorrectly")
    @camera_ns.response(HTTPStatus.LOCKED, "Camera config doesn't exist")
    @camera_ns.response(HTTPStatus.NOT_FOUND, "Camera config not found")
    # Fetches and returns camera config values from the currently selected camera
    def get(self, camera_id):
        session_db = start_session()

        # Fetch general cam config data
        camera: Camera = session_db.query(Camera).filter_by(camera_id=camera_id).first()

        if camera is None:
            session_db.close()
            return "Camera not found", HTTPStatus.NOT_FOUND

        # Ensure camera has at least one projection for backward compatibility
        if not camera.projections:
            self._create_default_projection(session_db, camera)
        
        # Get the active projection data
        active_projection = camera.get_active_projection()
        all_cam_config = camera.get_cam_config()
        
        # If there's an active projection, use its data instead of the legacy camera data
        if active_projection:
            all_cam_config["undistortion"] = active_projection["undistortion"]
            all_cam_config["source_points"] = active_projection["source_points"]
            all_cam_config["destination_points"] = active_projection["destination_points"]
        
        # Add projections list to the response
        all_cam_config["projections"] = camera.get_projections()
        all_cam_config["active_projection_id"] = active_projection["projection_id"] if active_projection else None

        session_db.close()
        return all_cam_config, HTTPStatus.OK
    
    def _create_default_projection(self, session_db, camera):
        """Create a default projection for backward compatibility"""
        from data_classes import Projection, Undistortion, SourcePoints, DestinationPoints
        from datetime import datetime
        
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
