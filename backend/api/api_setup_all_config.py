from flask_restx import Resource
from data_classes.setup import setup_ns
from http import HTTPStatus
from database.session import start_session
from data_classes import Setup, Detector, TeamDetector, Field, Camera


@setup_ns.route("/setup/<uuid:setup_id>/all-config")
class SetupAllConfig(Resource):
    # Return all the config info from a certain setup as a JSON
    @setup_ns.response(HTTPStatus.OK, "Setup all config correctly loaded")
    @setup_ns.response(HTTPStatus.UNAUTHORIZED, "Token is invalid")
    @setup_ns.response(HTTPStatus.BAD_REQUEST, "Missing fields or typed them incorrectly")
    @setup_ns.response(HTTPStatus.LOCKED, "Setup all config don't exist")
    @setup_ns.response(HTTPStatus.NOT_FOUND, "Setup all config not found")
    def get(self, setup_id):
        session_db = start_session()

        all_config = {}

        setup: Setup = session_db.query(Setup).filter_by(setup_id=setup_id).first()

        cameras: Camera = setup.cameras
        field: Field = setup.field
        camera_list = []

        for camera in cameras:
            # Get all projections for this camera
            projections_data = []
            for projection in camera.projections:
                projection_data = projection.get_projection_data()
                # Add image data to each projection
                projection_data["homography"] = {
                    "created": projection.created_at if projection.created_at else "2022-03-12 12:12:28",
                    "source": {
                        "dimensions": [camera.resolution_width, camera.resolution_height],
                        "filepath": camera.config_img_path if camera.config_img_path else "",
                        "points": [[point.x, point.y] for point in projection.source_points]
                    },
                    "destination": {
                        "dimensions": [field.pitch_width, field.pitch_height] if field else [0, 0],
                        "filepath": field.path if field else "",
                        "points": [[point.x, point.y] for point in projection.destination_points]
                    },
                }
                projection_data["distortion"] = {
                    "center": [projection.undistortion.x, projection.undistortion.y] if projection.undistortion else [0, 0],
                    "length": [projection.undistortion.w, projection.undistortion.h] if projection.undistortion else [0, 0],
                    "param": [projection.undistortion.k1, projection.undistortion.k2, projection.undistortion.k3,
                            projection.undistortion.p1, projection.undistortion.p2] if projection.undistortion else [0, 0, 0, 0, 0],
                    "zoom": projection.undistortion.zoom if projection.undistortion else 0,
                    "dimensions": [camera.resolution_width, camera.resolution_height]
                }
                projections_data.append(projection_data)

            camera_all_config = {
                "id": str(camera.camera_id),
                "resolution": [camera.resolution_width, camera.resolution_height],
                "position": camera.position,
                "field": {
                    "line_points": [[point.x, point.y] for point in camera.inner_points],
                    "outer_points": [[point.x, point.y] for point in camera.outer_points]
                },
                "projections": projections_data,
                "cropping": {
                    "type": camera.cropping_type,
                    "crops_xyxy": [
                        [[crop.top_left_x, crop.top_left_y], [crop.bottom_right_x, crop.bottom_right_y]]
                        for crop in camera.crops
                    ]
                },
                "path": camera.path,
                "time_format": "%Y%m%d-%H%M%S",
                "time_correction": camera.time_correction
            }
            camera_list.append(camera_all_config)

        all_config["cameras"] = camera_list

        detector: Detector = setup.detector
        all_config["detector"] = detector.get_config_id()["config"] if detector is not None else {}

        all_config["device"] = setup.device_type

        all_config["field_model"] = {
            "dimensions": [field.pitch_width, field.pitch_height],
            "path": [field.path],
            "left_top_corner": [field.left_top_x, field.left_top_y],
            "right_bottom_corner": [field.right_bottom_x, field.right_bottom_y]
        } if field is not None else {}

        all_config["output"] = {
            "path": setup.output_path,
            "extract_data_path": setup.extract_data_path,
            "fps": setup.output_fps
        }
        all_config["timestamps"] = {
            "start": str(setup.timestamp_start),
            "end": str(setup.timestamp_end),
            "format": "%Y-%m-%d %H:%M:%S"
        }
        all_config["debug"] = {
            "visualize": setup.debug_visualize
        }

        all_config["stop_team_after"] = setup.stop_team_after
        all_config["tracker_type"] = setup.tracker_type

        team_detector: TeamDetector = setup.team_detector
        all_config["team_detector"] = team_detector.get_config_id()["config"] if team_detector is not None else {}

        return all_config
