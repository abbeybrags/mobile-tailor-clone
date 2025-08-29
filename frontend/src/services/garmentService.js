import { api } from './api';

export const garmentService = {
  // Get all garments for a user
  async getGarments() {
    try {
      const response = await api.get('/garments');
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get a specific garment by ID
  async getGarment(id) {
    try {
      const response = await api.get(`/garments/${id}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Create a new garment
  async createGarment(garmentData) {
    try {
      const response = await api.post('/garments', garmentData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Update a garment
  async updateGarment(id, garmentData) {
    try {
      const response = await api.put(`/garments/${id}`, garmentData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Delete a garment
  async deleteGarment(id) {
    try {
      const response = await api.delete(`/garments/${id}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get garments by type
  async getGarmentsByType(type) {
    try {
      const response = await api.get(`/garments?type=${type}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get garments by status
  async getGarmentsByStatus(status) {
    try {
      const response = await api.get(`/garments?status=${status}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Update garment status
  async updateGarmentStatus(id, status) {
    try {
      const response = await api.patch(`/garments/${id}/status`, { status });
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  }
};

export default garmentService;
