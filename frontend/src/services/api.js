/**
 * API service for communicating with FastAPI backend.
 */

const API_BASE_URL = '/api';

class ApiService {
  getToken() {
    return localStorage.getItem('learnx_token');
  }

  setToken(token) {
    localStorage.setItem('learnx_token', token);
  }

  clearToken() {
    localStorage.removeItem('learnx_token');
    localStorage.removeItem('learnx_user');
  }

  async request(endpoint, options = {}) {
    const token = this.getToken();
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
      ...options,
      headers,
    };

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
      
      if (response.status === 401) {
        this.clearToken();
        // Redirect to login if unauthenticated and not trying to login/register
        if (!endpoint.includes('/auth/')) {
          window.location.href = '/login';
        }
      }

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || data.message || 'API request failed');
      }

      return data;
    } catch (error) {
      console.error(`API Error (${endpoint}):`, error);
      throw error;
    }
  }

  // Auth
  async login(email, password) {
    const data = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    this.setToken(data.access_token);
    const user = await this.getCurrentUser();
    localStorage.setItem('learnx_user', JSON.stringify(user));
    return { token: data.access_token, user };
  }

  async register(userData) {
    const data = await this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
    this.setToken(data.access_token);
    const user = await this.getCurrentUser();
    localStorage.setItem('learnx_user', JSON.stringify(user));
    return { token: data.access_token, user };
  }

  async getCurrentUser() {
    return await this.request('/auth/me');
  }

  // Student
  async getStudentDashboard() {
    return await this.request('/student/dashboard');
  }

  async getStudentProgress() {
    return await this.request('/student/progress');
  }

  async getStudentAssessments() {
    return await this.request('/student/assessments');
  }

  // Assessment
  async startAssessment() {
    return await this.request('/assessment/start', { method: 'POST' });
  }

  async getAssessment(id) {
    return await this.request(`/assessment/${id}`);
  }

  async submitAssessment(id, answers) {
    return await this.request(`/assessment/${id}/submit`, {
      method: 'POST',
      body: JSON.stringify({ answers }),
    });
  }

  async getAssessmentResults(id) {
    return await this.request(`/assessment/${id}/results`);
  }

  // Diagnosis
  async runDiagnosis(assessmentId) {
    return await this.request(`/diagnosis/${assessmentId}/run`, { method: 'POST' });
  }

  async getDiagnosis(assessmentId) {
    return await this.request(`/diagnosis/${assessmentId}`);
  }

  // Knowledge Graph
  async getKnowledgeGraph() {
    return await this.request('/knowledge-graph');
  }

  async getMyKnowledgeGraph() {
    return await this.request('/knowledge-graph/my-graph');
  }

  async getStudentKnowledgeGraph(studentId) {
    return await this.request(`/knowledge-graph/student/${studentId}`);
  }

  // Recommendations
  async getMyLatestRecommendation() {
    return await this.request('/recommendations/latest/me');
  }

  async completeIntervention(interventionId) {
    return await this.request(`/recommendations/${interventionId}/complete`, { method: 'POST' });
  }

  // Retest
  async startRetest(diagnosisId) {
    return await this.request(`/retest/start?diagnosis_id=${diagnosisId}`, { method: 'POST' });
  }

  async submitRetest(retestId, answers) {
    return await this.request(`/retest/${retestId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ answers }),
    });
  }

  async getRetestResults(retestId) {
    return await this.request(`/retest/${retestId}/results`);
  }

  // Teacher
  async getTeacherDashboard() {
    return await this.request('/teacher/dashboard');
  }

  async getTeacherStudents() {
    return await this.request('/teacher/students');
  }

  async getTeacherStudentDetail(studentId) {
    return await this.request(`/teacher/student/${studentId}`);
  }

  async getTeacherConcepts() {
    return await this.request('/teacher/concepts');
  }
}

export const api = new ApiService();
