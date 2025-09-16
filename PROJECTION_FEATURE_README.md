# Multiple Projections Feature Implementation

## Overview

This implementation adds support for multiple projections per camera in the configuration tool. Each projection can have its own homography and undistortion settings, allowing users to create and switch between different camera calibration configurations.

## Features Implemented

### Backend Changes

1. **New Data Model (`Projection`)**
   - `projection.py`: New entity that groups undistortion parameters with homography points
   - One-to-many relationship between Camera and Projection
   - Each projection has its own undistortion and homography data

2. **Updated Data Models**
   - `undistortion.py`: Added projection_id foreign key (nullable for backward compatibility)
   - `source_points.py`: Added projection_id foreign key (nullable for backward compatibility)
   - `destination_points.py`: Added projection_id foreign key (nullable for backward compatibility)
   - `camera.py`: Added projections relationship and helper methods

3. **New API Endpoints**
   - `GET /api/camera/{camera_id}/projections` - Get all projections for a camera
   - `POST /api/camera/{camera_id}/projections` - Create a new projection
   - `GET /api/camera/{camera_id}/projections/{projection_id}` - Get specific projection
   - `PUT /api/camera/{camera_id}/projections/{projection_id}` - Update projection
   - `DELETE /api/camera/{camera_id}/projections/{projection_id}` - Delete projection
   - `PUT /api/camera/{camera_id}/projections/{projection_id}/undistortion` - Update undistortion params
   - `PUT /api/camera/{camera_id}/projections/{projection_id}/homography` - Update homography points

4. **Updated Existing APIs**
   - Camera API now returns projection data and uses active projection data
   - Homography and undistortion APIs work with active projection when available

### Frontend Changes

1. **New Components**
   - `ProjectionManager.jsx`: UI component for managing projections
   - `ProjectionManager.module.css`: Styling for the projection manager

2. **Updated Components**
   - `AppContext.jsx`: Added projection state management
   - `CameraComponent.jsx`: Updated to handle projection data
   - `CamUndistortionComponent.jsx`: Added projection manager and updated API calls

3. **Features**
   - Create new projections (with option to copy from active projection)
   - Switch between projections
   - Rename projections
   - Delete projections
   - Visual indication of active projection
   - Automatic loading of projection data when switching

## Database Schema Changes

### New Tables
```sql
CREATE TABLE projections (
    projection_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    camera_id UUID NOT NULL REFERENCES cameras(camera_id) ON DELETE CASCADE,
    projection_name VARCHAR NOT NULL,
    is_active BOOLEAN DEFAULT FALSE,
    created_at VARCHAR DEFAULT '',
    updated_at VARCHAR DEFAULT ''
);
```

### Modified Tables
```sql
-- Add projection_id columns (nullable for backward compatibility)
ALTER TABLE undistortions ADD COLUMN projection_id UUID REFERENCES projections(projection_id) ON DELETE CASCADE;
ALTER TABLE source_points ADD COLUMN projection_id UUID REFERENCES projections(projection_id) ON DELETE CASCADE;
ALTER TABLE destination_points ADD COLUMN projection_id UUID REFERENCES projections(projection_id) ON DELETE CASCADE;
```

## Usage

### Creating a New Projection

1. Select a camera in the Camera page
2. Navigate to the "Homography & Undistortion" section
3. Click "Add New Projection" in the Projection Manager
4. Enter a name for the projection
5. Choose whether to copy settings from the active projection
6. Click "Create"

### Switching Between Projections

1. In the Projection Manager, find the projection you want to activate
2. Click the "Activate" button next to the projection name
3. The UI will automatically update with the new projection's settings

### Managing Projections

- **Rename**: Click the "Rename" button and enter a new name
- **Delete**: Click the "Delete" button (requires confirmation)
- **Active Indicator**: The active projection is highlighted and shows an "Active" badge

## Backward Compatibility

The implementation maintains backward compatibility:

1. **Database**: All new columns are nullable, so existing data continues to work
2. **API**: Legacy endpoints continue to work with cameras that don't have projections
3. **Frontend**: The system gracefully handles cameras without projections

## Testing

A test script is provided (`test_projections.py`) to verify the API endpoints work correctly. To run the tests:

1. Start the backend server
2. Update the `CAMERA_ID` variable in the test script with a valid camera ID
3. Uncomment the test function call and run the script

## Files Modified/Created

### Backend Files
- `backend/data_classes/projection.py` (new)
- `backend/api/api_camera_projection.py` (new)
- `backend/data_classes/undistortion.py` (modified)
- `backend/data_classes/source_points.py` (modified)
- `backend/data_classes/destination_points.py` (modified)
- `backend/data_classes/camera.py` (modified)
- `backend/data_classes/__init__.py` (modified)
- `backend/main.py` (modified)
- `backend/api/api_camera.py` (modified)
- `backend/api/api_camera_homography.py` (modified)
- `backend/api/api_camera_undistortion.py` (modified)

### Frontend Files
- `frontend/src/components/ProjectionManager.jsx` (new)
- `frontend/src/styles/ProjectionManager.module.css` (new)
- `frontend/src/context/AppContext.jsx` (modified)
- `frontend/src/components/CameraComponent.jsx` (modified)
- `frontend/src/components/camera_components/CamUndistortionComponent.jsx` (modified)

### Documentation Files
- `camera_page_analysis_report.md` (new)
- `PROJECTION_FEATURE_README.md` (new)
- `test_projections.py` (new)

## Future Enhancements

The following enhancements could be added in future versions:

1. **Projection Templates**: Pre-defined projection configurations
2. **Import/Export**: Save and load projection configurations
3. **Comparison Tools**: Side-by-side comparison of projections
4. **Batch Operations**: Apply settings to multiple projections
5. **Undo/Redo**: History of changes for projections
6. **Validation**: Automatic validation of projection settings
7. **Performance**: Caching and optimization for large numbers of projections

