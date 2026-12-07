const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

class ApiService {
  getAccessToken() {
    return localStorage.getItem('access_token');
  }

  getRefreshToken() {
    return localStorage.getItem('refresh_token');
  }

  setTokens(access, refresh) {
    if (access) localStorage.setItem('access_token', access);
    if (refresh) localStorage.setItem('refresh_token', refresh);
  }

  clearTokens() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('ems_user');
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    const token = this.getAccessToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    let response = await fetch(url, { ...options, headers });

    // Handle 401 Unauthorized by attempting token refresh
    if (response.status === 401 && this.getRefreshToken()) {
      const refreshed = await this.refreshToken();
      if (refreshed) {
        headers['Authorization'] = `Bearer ${this.getAccessToken()}`;
        response = await fetch(url, { ...options, headers });
      } else {
        this.clearTokens();
        window.location.href = '/login';
        throw new Error('Session expired. Please log in again.');
      }
    }

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const message = errorData.error || errorData.detail || JSON.stringify(errorData) || 'API request failed';
      throw new Error(message);
    }

    // If 204 No Content
    if (response.status === 204) return null;
    return response.json();
  }

  async refreshToken() {
    try {
      const refresh = this.getRefreshToken();
      if (!refresh) return false;
      const res = await fetch(`${API_BASE}/auth/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
      });
      if (res.ok) {
        const data = await res.json();
        this.setTokens(data.access, null);
        return true;
      }
      return false;
    } catch {
      return false;
    }
  }

  // --- Auth APIs ---
  async login(email, password) {
    const data = await this.request('/auth/login/', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    this.setTokens(data.access, data.refresh);
    localStorage.setItem('ems_user', JSON.stringify(data.user));
    return data;
  }

  logout() {
    this.clearTokens();
  }

  async getMe() {
    return this.request('/auth/me/');
  }

  async updateProfile(profileData) {
    return this.request('/auth/me/', {
      method: 'PATCH',
      body: JSON.stringify(profileData),
    });
  }

  async changePassword(old_password, new_password) {
    return this.request('/auth/change-password/', {
      method: 'POST',
      body: JSON.stringify({ old_password, new_password }),
    });
  }

  // --- Dashboard APIs ---
  async getAdminDashboardStats() {
    return this.request('/dashboard/admin/');
  }

  async getEmployeeDashboardStats() {
    return this.request('/dashboard/employee/');
  }

  // --- Departments ---
  async getDepartments() {
    return this.request('/departments/');
  }

  // --- Employees ---
  async getEmployees(params = {}) {
    const query = new URLSearchParams(params).toString();
    return this.request(`/employees/${query ? `?${query}` : ''}`);
  }

  async createEmployee(payload) {
    return this.request('/employees/', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  async deleteEmployee(id) {
    return this.request(`/employees/${id}/`, {
      method: 'DELETE',
    });
  }

  // --- Attendance ---
  async getMyAttendance() {
    return this.request('/attendance/my/');
  }

  async clockIn() {
    return this.request('/attendance/clock-in/', { method: 'POST' });
  }

  async clockOut() {
    return this.request('/attendance/clock-out/', { method: 'POST' });
  }

  async getAdminAttendance(params = {}) {
    const query = new URLSearchParams(params).toString();
    return this.request(`/attendance/${query ? `?${query}` : ''}`);
  }

  // --- Leave Management ---
  async getLeaves() {
    return this.request('/leaves/');
  }

  async getMyLeaves() {
    return this.request('/leaves/my_leaves/');
  }

  async getLeaveTypes() {
    return this.request('/leaves/types/');
  }

  async applyLeave(payload) {
    return this.request('/leaves/', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  async approveLeave(id) {
    return this.request(`/leaves/${id}/approve/`, { method: 'PATCH' });
  }

  async rejectLeave(id) {
    return this.request(`/leaves/${id}/reject/`, { method: 'PATCH' });
  }

  // --- Payroll & Payslips ---
  async getPayslips() {
    return this.request('/payslips/');
  }

  async getMyPayslips() {
    return this.request('/payslips/my_payslips/');
  }

  async getPayslip(id) {
    return this.request(`/payslips/${id}/`);
  }

  async generatePayslip(payload) {
    return this.request('/payslips/', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }
}

export const api = new ApiService();
