import React from 'react'
import { Check, X, CheckCircle2, XCircle } from 'lucide-react'
import { ReviewResult, ReviewSummary } from '../services/api'

interface ReviewSidebarProps {
    reviews: ReviewResult[]
    summary?: ReviewSummary
    onDecide: (id: string, decision: 'APPROVE' | 'REJECT') => void
    onDecideAll: (decision: 'APPROVE' | 'REJECT') => void
    isLoadingDecision: boolean
    onViolationClick: (id: string) => void
    activeViolationId?: string
}

const VIOLATION_TYPE_LABELS: Record<string, string> = {
    PATTERN: '패턴 위반',
    EXPRESSION: '표현 방식',
    CODE_MAPPING: '표준코드',
    FORBIDDEN_PHRASE: '금지 표현',
}

export default function ReviewSidebar({
    reviews,
    summary,
    onDecide,
    onDecideAll,
    isLoadingDecision,
    onViolationClick,
    activeViolationId,
}: ReviewSidebarProps) {
    const pendingReviews = reviews.filter((r) => r.user_decision === 'PENDING')

    return (
        <div className="sidebar">
            <h2 style={{ marginBottom: '1rem', fontSize: '1.25rem', fontWeight: 600 }}>검토 결과</h2>

            {/* Summary Stats */}
            {summary && (
                <div className="card" style={{ marginBottom: '1.5rem', padding: '1rem' }}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                        <div className="stat-item">
                            <div className="stat-label">전체 위반</div>
                            <div className="stat-value">{summary.total_violations}</div>
                        </div>
                        <div className="stat-item">
                            <div className="stat-label">대기 중</div>
                            <div className="stat-value text-warning">{summary.pending_count}</div>
                        </div>
                        <div className="stat-item">
                            <div className="stat-label">승인됨</div>
                            <div className="stat-value text-success">{summary.approved_count}</div>
                        </div>
                        <div className="stat-item">
                            <div className="stat-label">거절됨</div>
                            <div className="stat-value text-error">{summary.rejected_count}</div>
                        </div>
                    </div>
                </div>
            )}

            {/* Bulk Actions */}
            {pendingReviews.length > 0 && (
                <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem' }}>
                    <button
                        className="btn btn-success"
                        style={{ flex: 1, padding: '0.6rem' }}
                        onClick={() => onDecideAll('APPROVE')}
                        disabled={isLoadingDecision}
                    >
                        <CheckCircle2 size={16} />
                        모두 승인
                    </button>
                    <button
                        className="btn btn-danger"
                        style={{ flex: 1, padding: '0.6rem' }}
                        onClick={() => onDecideAll('REJECT')}
                        disabled={isLoadingDecision}
                    >
                        <XCircle size={16} />
                        모두 거절
                    </button>
                </div>
            )}

            {/* Violations List */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {reviews.map((review) => (
                    <div
                        key={review.id}
                        onClick={() => onViolationClick(review.id)}
                        className={`card violation-card ${activeViolationId === review.id ? 'active' : ''}`}
                        style={{
                            borderLeftWidth: '4px',
                            borderLeftColor:
                                review.user_decision === 'APPROVE'
                                    ? 'var(--success)'
                                    : review.user_decision === 'REJECT'
                                        ? 'var(--error)'
                                        : 'var(--warning)',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                            transform: activeViolationId === review.id ? 'translateX(-4px)' : 'none',
                        }}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span className="badge badge-pending">
                                {VIOLATION_TYPE_LABELS[review.violation_type]}
                            </span>
                            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                {review.location.page}p, {review.location.line_num}줄
                            </span>
                        </div>

                        <div className="violation-content">
                            <div className="violation-text">
                                <span className="label">위반:</span> {review.violated_text}
                            </div>
                            {review.suggested_fix && (
                                <div className="violation-fix">
                                    <span className="label">제안:</span> {review.suggested_fix}
                                </div>
                            )}
                        </div>

                        {review.review_comment && (
                            <p className="violation-comment">{review.review_comment}</p>
                        )}

                        {review.user_decision === 'PENDING' ? (
                            <div className="action-buttons" style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem' }}>
                                <button
                                    className="btn btn-sm btn-success-outline"
                                    onClick={(e) => {
                                        e.stopPropagation()
                                        onDecide(review.id, 'APPROVE')
                                    }}
                                    disabled={isLoadingDecision}
                                >
                                    <Check size={14} /> 승인
                                </button>
                                <button
                                    className="btn btn-sm btn-danger-outline"
                                    onClick={(e) => {
                                        e.stopPropagation()
                                        onDecide(review.id, 'REJECT')
                                    }}
                                    disabled={isLoadingDecision}
                                >
                                    <X size={14} /> 거절
                                </button>
                            </div>
                        ) : (
                            <div className={`decision-status ${review.user_decision.toLowerCase()}`}>
                                {review.user_decision === 'APPROVE' ? (
                                    <><CheckCircle2 size={14} /> 승인됨</>
                                ) : (
                                    <><XCircle size={14} /> 거절됨</>
                                )}
                            </div>
                        )}
                    </div>
                ))}

                {reviews.length === 0 && (
                    <div className="empty-state">
                        검토할 위반 사항이 없습니다.
                    </div>
                )}
            </div>

            <style>{`
        .stat-item { text-align: center; }
        .stat-label { font-size: 0.75rem; color: var(--text-muted); margin-bottom: 0.25rem; }
        .stat-value { font-size: 1.25rem; font-weight: 600; }
        .text-warning { color: var(--warning); }
        .text-success { color: var(--success); }
        .text-error { color: var(--error); }
        
        .violation-card:hover { box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
        .violation-card.active { background-color: #f8fafc; border-color: var(--primary); }
        
        .violation-content { 
          background: var(--background); 
          padding: 0.75rem; 
          border-radius: 0.5rem; 
          margin-bottom: 0.5rem;
          font-size: 0.875rem;
        }
        .violation-text { color: var(--error); margin-bottom: 0.25rem; }
        .violation-fix { color: var(--success); }
        .label { font-weight: 600; margin-right: 0.25rem; }
        
        .violation-comment { font-size: 0.875rem; color: var(--text-muted); }
        
        .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.75rem; flex: 1; }
        .btn-success-outline { border: 1px solid var(--success); color: var(--success); background: white; }
        .btn-success-outline:hover { background: var(--success); color: white; }
        .btn-danger-outline { border: 1px solid var(--error); color: var(--error); background: white; }
        .btn-danger-outline:hover { background: var(--error); color: white; }
        
        .decision-status { 
          margin-top: 0.75rem; 
          font-size: 0.875rem; 
          font-weight: 500; 
          display: flex; 
          align-items: center; 
          gap: 0.25rem; 
        }
        .decision-status.approve { color: var(--success); }
        .decision-status.reject { color: var(--error); }
        
        .empty-state { text-align: center; padding: 2rem; color: var(--text-muted); }
      `}</style>
        </div>
    )
}
