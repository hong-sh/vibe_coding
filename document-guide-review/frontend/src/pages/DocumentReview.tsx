import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, Loader2 } from 'lucide-react'
import { api } from '../services/api'
import MarkdownViewer from '../components/MarkdownViewer'
import ReviewSidebar from '../components/ReviewSidebar'

export default function DocumentReview() {
    const { id } = useParams<{ id: string }>()
    const navigate = useNavigate()
    const queryClient = useQueryClient()
    const [activeViolationId, setActiveViolationId] = useState<string | undefined>()

    const { data: document, isLoading: isLoadingDoc } = useQuery({
        queryKey: ['document', id],
        queryFn: () => api.getDocument(id!),
        enabled: !!id,
    })

    const { data: markdown = '' } = useQuery({
        queryKey: ['document-markdown', id],
        queryFn: () => api.getDocumentMarkdown(id!),
        enabled: !!id,
    })

    const { data: reviews = [] } = useQuery({
        queryKey: ['reviews', id],
        queryFn: () => api.getReviewResults(id!),
        enabled: !!id,
    })

    const { data: summary } = useQuery({
        queryKey: ['review-summary', id],
        queryFn: () => api.getReviewSummary(id!),
        enabled: !!id,
    })

    const decideMutation = useMutation({
        mutationFn: ({ violationId, decision }: { violationId: string; decision: 'APPROVE' | 'REJECT' }) =>
            api.submitDecisions(id!, [{ violation_id: violationId, decision }]),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['reviews', id] })
            queryClient.invalidateQueries({ queryKey: ['review-summary', id] })
        },
    })

    const decideAllMutation = useMutation({
        mutationFn: (decision: 'APPROVE' | 'REJECT') => api.decideAll(id!, decision),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['reviews', id] })
            queryClient.invalidateQueries({ queryKey: ['review-summary', id] })
        },
    })

    const handleDecide = (violationId: string, decision: 'APPROVE' | 'REJECT') => {
        decideMutation.mutate({ violationId, decision })
    }

    const handleDecideAll = (decision: 'APPROVE' | 'REJECT') => {
        if (confirm(decision === 'APPROVE' ? '모든 항목을 승인하시겠습니까?' : '모든 항목을 거절하시겠습니까?')) {
            decideAllMutation.mutate(decision)
        }
    }

    if (isLoadingDoc) {
        return (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
                <Loader2 className="animate-spin" size={32} />
            </div>
        )
    }

    return (
        <div className="layout">
            {/* Main Content */}
            <div className="main-content" style={{ marginRight: '400px', width: 'calc(100% - 400px)' }}>
                <header className="header" style={{ marginBottom: '1rem', border: 'none', padding: '0 0 1rem 0' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <button className="btn btn-secondary" onClick={() => navigate('/')}>
                            <ArrowLeft size={16} />
                        </button>
                        <h1 style={{ fontSize: '1.5rem' }}>{document?.original_filename}</h1>
                    </div>
                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                        {/* 상태 및 메타 정보 표시 가능 */}
                        <span className={`badge badge-${document?.status === 'COMPLETED' ? 'completed' : 'processing'}`}>
                            {document?.status}
                        </span>
                        {document?.status === 'COMPLETED' && (
                            <button
                                className="btn btn-primary"
                                onClick={async () => {
                                    try {
                                        const blob = await api.downloadReport(id!)
                                        const url = window.URL.createObjectURL(blob)
                                        const link = document.createElement('a')
                                        link.href = url
                                        link.setAttribute('download', `Report_${document?.original_filename}.docx`)
                                        document.body.appendChild(link)
                                        link.click()
                                        link.remove()
                                    } catch (e) {
                                        alert('리포트 다운로드 실패')
                                    }
                                }}
                            >
                                리포트 다운로드
                            </button>
                        )}
                    </div>
                </header>

                <div className="container" style={{ padding: 0 }}>
                    <MarkdownViewer
                        content={markdown}
                        reviews={reviews}
                        onViolationClick={setActiveViolationId}
                        highlightedViolationId={activeViolationId}
                    />
                </div>
            </div>

            {/* Sidebar */}
            <ReviewSidebar
                reviews={reviews}
                summary={summary}
                onDecide={handleDecide}
                onDecideAll={handleDecideAll}
                isLoadingDecision={decideMutation.isPending || decideAllMutation.isPending}
                onViolationClick={setActiveViolationId}
                activeViolationId={activeViolationId}
            />
        </div>
    )
}
