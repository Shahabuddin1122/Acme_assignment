import React, { useState, useContext, useEffect } from 'react';
import axios from 'axios';
import { AppContext } from '../context/AppContext';
import styles from '../styles/ProjectionManager.module.css';

const ProjectionManager = () => {
  const { 
    currentCamId, 
    projections, 
    setProjections, 
    activeProjectionId, 
    setActiveProjectionId,
    setUndParams,
    setHgSrcPts,
    setHgDstPts
  } = useContext(AppContext);

  const [isCreating, setIsCreating] = useState(false);
  const [newProjectionName, setNewProjectionName] = useState('');
  const [copyFromActive, setCopyFromActive] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Load projections when camera changes
  useEffect(() => {
    if (currentCamId) {
      loadProjections();
    } else {
      setProjections([]);
      setActiveProjectionId(null);
    }
  }, [currentCamId]);

  const loadProjections = async () => {
    if (!currentCamId) return;

    try {
      setLoading(true);
      const response = await axios.get(
        `${import.meta.env.VITE_API_URL}/api/camera/${currentCamId}/projections`
      );
      setProjections(response.data);
      
      // Find and set the active projection
      const activeProjection = response.data.find(proj => proj.is_active);
      if (activeProjection) {
        setActiveProjectionId(activeProjection.projection_id);
        // Update the context with active projection data
        setUndParams(activeProjection.undistortion);
        setHgSrcPts(activeProjection.source_points);
        setHgDstPts(activeProjection.destination_points);
      }
    } catch (error) {
      console.error('Error loading projections:', error);
      setError('Failed to load projections');
    } finally {
      setLoading(false);
    }
  };

  const createProjection = async () => {
    if (!currentCamId || !newProjectionName.trim()) return;

    try {
      setLoading(true);
      const response = await axios.post(
        `${import.meta.env.VITE_API_URL}/api/camera/${currentCamId}/projections`,
        {
          projection_name: newProjectionName.trim(),
          copy_from_active: copyFromActive
        }
      );

      // Reload projections to get the updated list
      await loadProjections();
      
      // Set the new projection as active
      const newProjectionId = response.data.projection_id;
      await setProjectionActive(newProjectionId);
      
      // Reset form
      setNewProjectionName('');
      setIsCreating(false);
    } catch (error) {
      console.error('Error creating projection:', error);
      setError('Failed to create projection');
    } finally {
      setLoading(false);
    }
  };

  const setProjectionActive = async (projectionId) => {
    if (!currentCamId) return;

    try {
      setLoading(true);
      await axios.put(
        `${import.meta.env.VITE_API_URL}/api/camera/${currentCamId}/projections/${projectionId}`,
        { is_active: true }
      );

      setActiveProjectionId(projectionId);
      
      // Find the projection and update context
      const projection = projections.find(proj => proj.projection_id === projectionId);
      if (projection) {
        setUndParams(projection.undistortion);
        setHgSrcPts(projection.source_points);
        setHgDstPts(projection.destination_points);
      }

      // Reload projections to update active status
      await loadProjections();
      
      // Clear any previous errors
      setError(null);
    } catch (error) {
      console.error('Error setting active projection:', error);
      setError('Failed to switch projection');
    } finally {
      setLoading(false);
    }
  };

  const deleteProjection = async (projectionId) => {
    if (!currentCamId || !window.confirm('Are you sure you want to delete this projection?')) return;

    try {
      setLoading(true);
      await axios.delete(
        `${import.meta.env.VITE_API_URL}/api/camera/${currentCamId}/projections/${projectionId}`
      );

      // If we deleted the active projection, clear the context
      if (projectionId === activeProjectionId) {
        setActiveProjectionId(null);
        setUndParams(null);
        setHgSrcPts(null);
        setHgDstPts(null);
      }

      // Reload projections
      await loadProjections();
    } catch (error) {
      console.error('Error deleting projection:', error);
      setError('Failed to delete projection');
    } finally {
      setLoading(false);
    }
  };

  const renameProjection = async (projectionId, newName) => {
    if (!currentCamId || !newName.trim()) return;

    try {
      await axios.put(
        `${import.meta.env.VITE_API_URL}/api/camera/${currentCamId}/projections/${projectionId}`,
        { projection_name: newName.trim() }
      );

      // Reload projections
      await loadProjections();
    } catch (error) {
      console.error('Error renaming projection:', error);
      setError('Failed to rename projection');
    }
  };

  const refreshCurrentProjection = async () => {
    if (!currentCamId || !activeProjectionId) return;

    try {
      setLoading(true);
      await loadProjections();
      
      // Update context with fresh data
      const projection = projections.find(proj => proj.projection_id === activeProjectionId);
      if (projection) {
        setUndParams(projection.undistortion);
        setHgSrcPts(projection.source_points);
        setHgDstPts(projection.destination_points);
      }
    } catch (error) {
      console.error('Error refreshing projection:', error);
      setError('Failed to refresh projection data');
    } finally {
      setLoading(false);
    }
  };

  if (!currentCamId) {
    return null;
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h3>Projections</h3>
        <div className={styles.controls}>
          <select 
            value={activeProjectionId || ''} 
            onChange={(e) => {
              if (e.target.value) {
                setProjectionActive(e.target.value);
              }
            }}
            className={styles.projectionSelect}
            disabled={loading}
          >
            <option value="">Select Projection</option>
            {projections.map((projection) => (
              <option key={projection.projection_id} value={projection.projection_id}>
                {projection.projection_name} {projection.is_active ? '(Active)' : ''}
              </option>
            ))}
          </select>
          
          <button 
            onClick={refreshCurrentProjection}
            className={styles.refreshButton}
            disabled={loading || !activeProjectionId}
            title="Refresh Current Projection"
          >
            Refresh
          </button>
          <button 
            onClick={() => setIsCreating(true)}
            className={styles.addButton}
            disabled={loading}
            title="Add New Projection"
          >
            + Add
          </button>
        </div>
      </div>
      
      {error && (
        <div className={styles.errorMessage}>
          <p>{error}</p>
          <button onClick={() => setError(null)}>Dismiss</button>
        </div>
      )}

      {isCreating && (
        <div className={styles.createForm}>
          <input
            type="text"
            value={newProjectionName}
            onChange={(e) => setNewProjectionName(e.target.value)}
            placeholder="Enter projection name"
            className={styles.nameInput}
            autoFocus
          />
          <label className={styles.checkboxLabel}>
            <input
              type="checkbox"
              checked={copyFromActive}
              onChange={(e) => setCopyFromActive(e.target.checked)}
            />
            Copy from active projection
          </label>
          <div className={styles.formActions}>
            <button 
              onClick={createProjection}
              disabled={loading || !newProjectionName.trim()}
              className={styles.createButton}
            >
              Create
            </button>
            <button 
              onClick={() => {
                setIsCreating(false);
                setNewProjectionName('');
              }}
              className={styles.cancelButton}
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {projections.length > 0 && (
        <div className={styles.projectionList}>
          {projections.map((projection) => (
            <div 
              key={projection.projection_id} 
              className={`${styles.projectionItem} ${projection.is_active ? styles.active : ''}`}
              onClick={() => {
                if (!projection.is_active) {
                  setProjectionActive(projection.projection_id);
                }
              }}
              style={{ cursor: projection.is_active ? 'default' : 'pointer' }}
            >
              <div className={styles.projectionInfo}>
                <span className={styles.projectionName}>{projection.projection_name}</span>
                {projection.is_active && <span className={styles.activeBadge}>Active</span>}
                {!projection.is_active && <span className={styles.inactiveHint}>Click to activate</span>}
              </div>
              <div className={styles.projectionActions}>
                <button 
                  onClick={(e) => {
                    e.stopPropagation();
                    const newName = prompt('Enter new name:', projection.projection_name);
                    if (newName && newName !== projection.projection_name) {
                      renameProjection(projection.projection_id, newName);
                    }
                  }}
                  className={styles.actionButton}
                  disabled={loading}
                  title="Rename projection"
                >
                </button>
                <button 
                  onClick={(e) => {
                    e.stopPropagation();
                    deleteProjection(projection.projection_id);
                  }}
                  className={styles.deleteButton}
                  disabled={loading}
                  title="Delete projection"
                >
                  ✕
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {loading && <div className={styles.loadingMessage}>Loading...</div>}
    </div>
  );
};

export default ProjectionManager;

