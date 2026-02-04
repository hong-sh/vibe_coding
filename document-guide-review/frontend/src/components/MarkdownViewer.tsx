import React, { useMemo } from 'react'
import ReactMarkdown from 'react-markdown'
import { ReviewResult } from '../services/api.ts'

interface MarkdownViewerProps {
    content: string
    reviews: ReviewResult[]
    onViolationClick: (id: string) => void
    highlightedViolationId?: string
}

export default function MarkdownViewer({
    content,
    reviews,
    onViolationClick,
    highlightedViolationId,
}: MarkdownViewerProps) {

    // 간단한 하이라이팅 로직 (실제로는 복잡한 오프셋 계산 필요)
    // 여기서는 MVP로 텍스트 매칭 기반 하이라이팅을 시도하거나,
    // Markdown 렌더링 후 DOM 조작을 하는 방식보다는
    // custom renderer를 사용하여 특정 텍스트를 감싸는 방식을 사용합니다.

    const components = useMemo(() => {
        return {
            // 텍스트 노드 렌더링 커스터마이징은 ReactMarkdown에서 쉽지 않으므로
            // 여기서는 문단(p) 단위로 렌더링하며 내부 텍스트를 검사합니다.
            p: ({ children }: any) => {
                if (!children) return <p />

                // 텍스트 노드인 경우에만 처리
                // 복잡한 구조일 경우 재귀적으로 처리해야 하지만 MVP는 텍스트만 고려
                const textToRender = Array.isArray(children)
                    ? children.map((child: any) => (typeof child === 'string' ? child : '')).join('')
                    : (typeof children === 'string' ? children : '')

                if (!textToRender) return <p>{children}</p>

                // 하이라이팅 적용
                // 1. 위반 사항 중 현재 텍스트에 포함된 것 찾기
                const matchedReviews = reviews.filter(r => textToRender.includes(r.violated_text))

                if (matchedReviews.length === 0) {
                    return <p style={{ lineHeight: '1.8' }}>{children}</p>
                }

                // 2. 텍스트 분할 및 하이라이트 (단순 구현: 첫 번째 매칭만 처리하거나 split 사용)
                // 여러 위반 사항이 겹칠 수 있으므로 복잡하지만, 여기서는 가장 긴 위반 사항 하나만 처리하거나
                // 간단히 split으로 처리

                let elements: (string | JSX.Element)[] = [textToRender]

                matchedReviews.forEach(review => {
                    const newElements: (string | JSX.Element)[] = []
                    elements.forEach(el => {
                        if (typeof el !== 'string') {
                            newElements.push(el)
                            return
                        }

                        const parts = el.split(review.violated_text)
                        parts.forEach((part, idx) => {
                            newElements.push(part)
                            if (idx < parts.length - 1) {
                                const isHighlighted = highlightedViolationId === review.id
                                newElements.push(
                                    <span
                                        key={`${review.id}-${idx}`}
                                        onClick={(e) => {
                                            e.stopPropagation()
                                            onViolationClick(review.id)
                                        }}
                                        style={{
                                            backgroundColor: isHighlighted ? 'rgba(239, 68, 68, 0.4)' : 'rgba(239, 68, 68, 0.2)',
                                            borderBottom: '2px solid var(--error)',
                                            cursor: 'pointer',
                                            transition: 'background-color 0.2s',
                                            padding: '0 2px',
                                            borderRadius: '2px'
                                        }}
                                    >
                                        {review.violated_text}
                                    </span>
                                )
                            }
                        })
                    })
                    elements = newElements
                })

                return <p style={{ lineHeight: '1.8' }}>{elements}</p>
            }
        }
    }, [reviews, highlightedViolationId, onViolationClick])

    // MVP: 단순 마크다운 렌더링 + 상단에 경고 메시지
    return (
        <div className="document-viewer">
            {/* 
           TODO: 실제 하이라이팅 구현은 복잡도가 높으므로 (Markdown -> HTML 매핑),
           MVP 단계에서는 원본 텍스트 매칭 방식이나, 단순히 텍스트를 보여주는 것으로 시작.
           추후 Phase 3 세부 과제로 고도화 예정.
        */}
            <ReactMarkdown
                components={components}
                className="markdown-body"
            >
                {content}
            </ReactMarkdown>
        </div>
    )
}
