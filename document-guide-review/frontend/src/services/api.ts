import axios, { AxiosError, AxiosInstance } from 'axios'

const BASE_URL = '/api/v1'

// Types
export interface Document {
    id: string
    status: 'UPLOADING' | 'PARSING' | 'REVIEWING' | 'COMPLETED' | 'FAILED'
    original_filename: string
    upload_time: string
    review_start_time?: string
    review_end_time?: string
    error_message?: string
}

export interface ReviewResult {
    id: string
    document_id: string
    violation_type: 'PATTERN' | 'EXPRESSION' | 'CODE_MAPPING' | 'FORBIDDEN_PHRASE'
    violated_text: string
    suggested_fix?: string
    location: {
        page: number
        line_num: number
        start_offset: number
        end_offset: number
    }
    review_comment?: string
    user_decision: 'PENDING' | 'APPROVE' | 'REJECT'
    similarity_score?: number
}

export interface ReviewSummary {
    total_violations: number
    pending_count: number
    approved_count: number
    rejected_count: number
    by_type: Record<string, number>
}

export interface Guide {
    id: string
    name: string
    type: string
    version: number
    is_active: boolean
    rule_count?: number
}

export interface User {
    id: string
    username: string
    email: string
    is_active: boolean
    roles: string[]
}

// API Client
class ApiClient {
    private client: AxiosInstance

    constructor() {
        this.client = axios.create({
            baseURL: BASE_URL,
            headers: {
                'Content-Type': 'application/json',
            },
        })

        // Add auth token to requests
        this.client.interceptors.request.use((config) => {
            const token = localStorage.getItem('token')
            if (token) {
                config.headers.Authorization = `Bearer ${token}`
            }
            return config
        })

        // Handle 401 errors
        this.client.interceptors.response.use(
            (response) => response,
            (error: AxiosError) => {
                if (error.response?.status === 401) {
                    localStorage.removeItem('token')
                    window.location.href = '/login'
                }
                return Promise.reject(error)
            }
        )
    }

    // Auth
    async login(username: string, password: string) {
        const response = await this.client.post<{ access_token: string }>('/users/login', {
            username,
            password,
        })
        localStorage.setItem('token', response.data.access_token)
        return response.data
    }

    async register(username: string, email: string, password: string) {
        const response = await this.client.post<User>('/users/register', {
            username,
            email,
            password,
        })
        return response.data
    }

    async getCurrentUser() {
        const response = await this.client.get<User>('/users/me')
        return response.data
    }

    // Documents
    async uploadDocument(file: File) {
        const formData = new FormData()
        formData.append('file', file)
        const response = await this.client.post<{ id: string; status: string; message: string }>(
            '/documents/upload',
            formData,
            { headers: { 'Content-Type': 'multipart/form-data' } }
        )
        return response.data
    }

    async getDocuments() {
        const response = await this.client.get<Document[]>('/documents')
        return response.data
    }

    async getDocument(id: string) {
        const response = await this.client.get<Document>(`/documents/${id}`)
        return response.data
    }

    async getDocumentStatus(id: string) {
        const response = await this.client.get<Document>(`/documents/${id}/status`)
        return response.data
    }

    async getDocumentMarkdown(id: string) {
        const response = await this.client.get<string>(`/documents/${id}/markdown`, {
            responseType: 'text',
        })
        return response.data
    }

    async downloadReport(id: string) {
        const response = await this.client.get(`/documents/${id}/report`, {
            responseType: 'blob'
        })
        return response.data
    }

    // Reviews
    async getReviewResults(documentId: string) {
        const response = await this.client.get<ReviewResult[]>(
            `/documents/${documentId}/review-results`
        )
        return response.data
    }

    async getReviewSummary(documentId: string) {
        const response = await this.client.get<ReviewSummary>(
            `/documents/${documentId}/review-results/summary`
        )
        return response.data
    }

    async submitDecisions(documentId: string, decisions: { violation_id: string; decision: string }[]) {
        const response = await this.client.post(`/documents/${documentId}/review-results/decide`, {
            decisions,
        })
        return response.data
    }

    async decideAll(documentId: string, decision: 'APPROVE' | 'REJECT') {
        const response = await this.client.post(
            `/documents/${documentId}/review-results/decide-all`,
            null,
            { params: { decision } }
        )
        return response.data
    }

    // Guides
    async getGuides() {
        const response = await this.client.get<Guide[]>('/guides')
        return response.data
    }

    async getGuide(id: string) {
        const response = await this.client.get(`/guides/${id}`)
        return response.data
    }

    async createGuide(data: any) {
        const response = await this.client.post('/guides', data)
        return response.data
    }

    async deleteGuide(id: string) {
        const response = await this.client.delete(`/guides/${id}`)
        return response.data
    }
}

export const api = new ApiClient()
