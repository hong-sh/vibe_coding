import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Upload, FileText, Clock, CheckCircle, XCircle, LogOut } from 'lucide-react'
import { api, Document } from '../services/api'
import { useAuthStore } from '../hooks/useAuth'

const STATUS_LABELS: Record<string, { label: string; class: string }> = {
    UPLOADING: { label: '업로드 중', class: 'badge-processing' },
    PARSING: { label: '파싱 중', class: 'badge-processing' },
    REVIEWING: { label: '검토 중', class: 'badge-processing' },
    COMPLETED: { label: '완료', class: 'badge-completed' },
    FAILED: { label: '실패', class: 'badge-failed' },
}

export default function Dashboard() {
    const [isDragOver, setIsDragOver] = useState(false)
    const navigate = useNavigate()
    const queryClient = useQueryClient()
    const { user, logout } = useAuthStore()

    const { data: documents = [], isLoading } = useQuery({
        queryKey: ['documents'],
        queryFn: api.getDocuments,
        refetchInterval: 5000, // Poll every 5 seconds for status updates
    })

    const uploadMutation = useMutation({
        mutationFn: (file: File) => api.uploadDocument(file),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['documents'] })
        },
    })

    const handleDrop = useCallback(
        (e: React.DragEvent) => {
            e.preventDefault()
            setIsDragOver(false)
            const file = e.dataTransfer.files[0]
            if (file) {
                uploadMutation.mutate(file)
            }
        },
        [uploadMutation]
    )

    const handleFileSelect = useCallback(
        (e: React.ChangeEvent<HTMLInputElement>) => {
            const file = e.target.files?.[0]
            if (file) {
                uploadMutation.mutate(file)
            }
        },
        [uploadMutation]
    )

    const handleDocumentClick = (doc: Document) => {
        if (doc.status === 'COMPLETED') {
            navigate(`/documents/${doc.id}`)
        }
    }

    return (
        <div className="layout">
            <div className="main-content">
                <header className="header">
                    <h1>DocumentGuideReview</h1>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <button className="btn btn-secondary" onClick={() => navigate('/admin/guides')}>
                            가이드 관리
                        </button>
                        <span style={{ color: 'var(--text-muted)' }}>{user?.username}</span>
                        <button className="btn btn-secondary" onClick={logout}>
                            <LogOut size={16} />
                            로그아웃
                        </button>
                    </div>
                </header>

                <div className="container" style={{ marginTop: '2rem' }}>
                    {/* Upload Area */}
                    <div
                        className={`upload-area ${isDragOver ? 'dragover' : ''}`}
                        onDragOver={(e) => {
                            e.preventDefault()
                            setIsDragOver(true)
                        }}
                        onDragLeave={() => setIsDragOver(false)}
                        onDrop={handleDrop}
                        onClick={() => document.getElementById('file-input')?.click()}
                    >
                        <input
                            id="file-input"
                            type="file"
                            accept=".pdf,.docx"
                            style={{ display: 'none' }}
                            onChange={handleFileSelect}
                        />
                        {uploadMutation.isPending ? (
                            <>
                                <div className="spinner" style={{ margin: '0 auto 1rem' }} />
                                <p>업로드 중...</p>
                            </>
                        ) : (
                            <>
                                <Upload size={48} color="var(--primary)" style={{ marginBottom: '1rem' }} />
                                <p style={{ fontWeight: 500, marginBottom: '0.5rem' }}>
                                    문서를 드래그하거나 클릭하여 업로드
                                </p>
                                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                                    PDF, Word 파일 지원 (최대 100MB)
                                </p>
                            </>
                        )}
                    </div>

                    {/* Documents List */}
                    <div className="card" style={{ marginTop: '2rem' }}>
                        <h2 style={{ marginBottom: '1rem' }}>내 문서</h2>

                        {isLoading ? (
                            <div style={{ textAlign: 'center', padding: '3rem' }}>
                                <div className="spinner" style={{ margin: '0 auto' }} />
                            </div>
                        ) : documents.length === 0 ? (
                            <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                                <FileText size={48} style={{ marginBottom: '1rem', opacity: 0.5 }} />
                                <p>아직 업로드된 문서가 없습니다.</p>
                            </div>
                        ) : (
                            <table>
                                <thead>
                                    <tr>
                                        <th>파일명</th>
                                        <th>상태</th>
                                        <th>업로드 시간</th>
                                        <th>검토 완료</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {documents.map((doc) => {
                                        const status = STATUS_LABELS[doc.status] || STATUS_LABELS.UPLOADING
                                        return (
                                            <tr
                                                key={doc.id}
                                                onClick={() => handleDocumentClick(doc)}
                                                style={{
                                                    cursor: doc.status === 'COMPLETED' ? 'pointer' : 'default',
                                                }}
                                            >
                                                <td>
                                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                                        <FileText size={20} color="var(--primary)" />
                                                        {doc.original_filename}
                                                    </div>
                                                </td>
                                                <td>
                                                    <span className={`badge ${status.class}`} style={{ display: 'flex', gap: '0.25rem', padding: '0.35rem 0.75rem' }}>
                                                        {doc.status === 'UPLOADING' && <Loader2 size={12} className="animate-spin" />}
                                                        {doc.status === 'PARSING' && <Loader2 size={12} className="animate-spin" />}
                                                        {doc.status === 'REVIEWING' && <Loader2 size={12} className="animate-spin" />}
                                                        {status.label}
                                                    </span>
                                                </td>
                                                <td>
                                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                                        <Clock size={14} color="var(--text-muted)" />
                                                        {new Date(doc.upload_time).toLocaleString('ko-KR')}
                                                    </div>
                                                </td>
                                                <td>
                                                    {doc.review_end_time ? (
                                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                                            <CheckCircle size={14} color="var(--success)" />
                                                            {new Date(doc.review_end_time).toLocaleString('ko-KR')}
                                                        </div>
                                                    ) : doc.status === 'FAILED' ? (
                                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                                            <XCircle size={14} color="var(--error)" />
                                                            {doc.error_message || '오류 발생'}
                                                        </div>
                                                    ) : (
                                                        '-'
                                                    )}
                                                </td>
                                            </tr>
                                        )
                                    })}
                                </tbody>
                            </table>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}
