import axios from "axios";

const API_URL = process.env.REACT_APP_API_URL || "http://localhost:8000/api/v1";

const api = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// ==================== PERIODS ====================

export const periodAPI = {
  createPeriod: (data) => api.post("/periods/", data),
  listPeriods: () => api.get("/periods/"),
  getPeriod: (periodId) => api.get(`/periods/${periodId}`),
  updatePeriod: (periodId, data) => api.put(`/periods/${periodId}`, data),
  deletePeriod: (periodId) => api.delete(`/periods/${periodId}`),
};

// ==================== ROSTER ====================

export const rosterAPI = {
  uploadRoster: (periodId, file) => {
    const formData = new FormData();
    formData.append("file", file);
    return api.post(`/roster/${periodId}/upload`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  getRoster: (periodId, skip = 0, limit = 100) =>
    api.get(`/roster/${periodId}`, { params: { skip, limit } }),
  getRosterCount: (periodId) => api.get(`/roster/${periodId}/count`),
  clearRoster: (periodId) => api.delete(`/roster/${periodId}`),
};

// ==================== VARIABLES ====================

export const variablesAPI = {
  createVariable: (data) => api.post("/variables/", data),
  getVariables: (periodId) => api.get(`/variables/${periodId}`),
  updateVariable: (variableId, data) =>
    api.put(`/variables/${variableId}`, data),
  deleteVariable: (variableId) => api.delete(`/variables/${variableId}`),
  getVariablesCount: (periodId) => api.get(`/variables/${periodId}/count`),
};

// ==================== SYNC & INGESTION ====================

export const syncAPI = {
  uploadResponses: (periodId, file, adminUser = "system") => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("admin_user", adminUser);
    return api.post(`/sync/${periodId}/upload-responses`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  getResponses: (periodId, validatedOnly = false, skip = 0, limit = 100) =>
    api.get(`/sync/${periodId}/responses`, {
      params: { validated_only: validatedOnly, skip, limit },
    }),
  getExceptions: (periodId, resolvedOnly = false, skip = 0, limit = 100) =>
    api.get(`/sync/${periodId}/exceptions`, {
      params: { resolved_only: resolvedOnly, skip, limit },
    }),
  resolveException: (exceptionId, isResolved = true, notes = "") =>
    api.put(`/sync/exceptions/${exceptionId}/resolve`, {
      is_resolved: isResolved,
      resolution_notes: notes,
    }),
  getSyncStats: (periodId) => api.get(`/sync/${periodId}/stats`),
};

// ==================== HEALTH CHECK ====================

export const systemAPI = {
  healthCheck: () => api.get("/../health"),
  getInfo: () => api.get("/../"),
};

export default api;
