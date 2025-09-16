# Camera Page Analysis Report

## Critical Issues (Must Fix)

### Issue 1: Data Model Limitation - Single Projection Per Camera
**Why:** The current data model only supports one undistortion configuration and one set of homography points per camera. The `Camera` model has a one-to-one relationship with `Undistortion` and fixed relationships with `SourcePoints` and `DestinationPoints`.

**How to fix:** 
- Create a new `Projection` entity that groups undistortion parameters with homography points
- Modify the `Camera` model to have a one-to-many relationship with `Projection`
- Update API endpoints to handle projection selection and management

### Issue 2: State Management Race Conditions
**Why:** Multiple useEffect hooks in `CamUndistortionComponent` and `CamPitchMarkingComponent` can cause race conditions when loading data from the backend, leading to inconsistent UI state.

**How to fix:**
- Implement proper loading states and data initialization guards
- Use a single source of truth for camera configuration data
- Add proper error handling and retry mechanisms

### Issue 3: Coordinate System Inconsistencies
**Why:** The coordinate normalization/denormalization logic differs between components and can cause points to be displayed incorrectly when switching between cameras or after image changes.

**How to fix:**
- Standardize coordinate transformation functions across all components
- Implement proper coordinate system validation
- Add visual feedback for coordinate system changes

## Nice-to-Have Optimizations (v2)

### Optimization 1: Performance Improvements
**Why:** The current implementation recalculates undistortion and homography transformations on every parameter change, which can be slow for large images.

**How to fix:**
- Implement debounced updates with longer delays for expensive operations
- Add image caching and lazy loading
- Use Web Workers for heavy computations

### Optimization 2: Enhanced User Experience
**Why:** The current UI lacks visual feedback for loading states, error conditions, and operation progress.

**How to fix:**
- Add loading spinners and progress indicators
- Implement better error messages and recovery options
- Add keyboard shortcuts for common operations
- Improve responsive design for different screen sizes

### Optimization 3: Advanced Features
**Why:** The current system lacks advanced features that would improve workflow efficiency.

**How to fix:**
- Add projection templates and presets
- Implement undo/redo functionality
- Add batch operations for multiple cameras
- Include projection comparison tools

