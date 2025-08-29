import { api } from './api';

// Get all measurements for a user
export async function getMeasurements() {
  try {
    const response = await api.get('/measurements');
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
}

// Get a specific measurement by ID
export async function getMeasurement(id) {
  try {
    const response = await api.get(`/measurements/${id}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
}

// Create a new measurement
export async function createMeasurement(measurementData) {
  try {
    const response = await api.post('/measurements', measurementData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
}

// Update a measurement
export async function updateMeasurement(id, measurementData) {
  try {
    const response = await api.put(`/measurements/${id}`, measurementData);
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
}

// Delete a measurement
export async function deleteMeasurement(id) {
  try {
    const response = await api.delete(`/measurements/${id}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
}

// Get measurements for a specific garment type
export async function getMeasurementsByGarmentType(garmentType) {
  try {
    const response = await api.get(`/measurements?garment_type=${garmentType}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
}

export const measurementService = {
  getMeasurements,
  getMeasurement,
  createMeasurement,
  updateMeasurement,
  deleteMeasurement,
  getMeasurementsByGarmentType
};

export default measurementService;
