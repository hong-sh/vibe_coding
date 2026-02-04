import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Trash2, Edit2, Save, X, ChevronDown, ChevronRight, Check } from 'lucide-react'
import { api, Guide } from '../services/api'
import { useNavigate } from 'react-router-dom'

interface GuideFormData {
    name: string
    description: string
    type: string
    rules: { rule_content: any }[]
}

const GUIDE_TYPES = [
    { value: 'PATTERN', label: '패턴 검사' },
    { value: 'EXPRESSION', label: '표현 방식' },
    { value: 'CODE_MAPPING', label: '표준코드' },
    { value: 'FORBIDDEN_PHRASE', label: '금지 표현' },
]

export default function AdminGuide() {
    const navigate = useNavigate()
    const queryClient = useQueryClient()
    const [isCreating, setIsCreating] = useState(false)
    const [formData, setFormData] = useState<GuideFormData>({
        name: '',
        description: '',
        type: 'PATTERN',
        rules: [],
    })

    // Rule input state based on type
    const [ruleInput, setRuleInput] = useState<any>({})

    const { data: guides = [] } = useQuery({
        queryKey: ['guides'],
        queryFn: api.getGuides,
    })

    const createMutation = useMutation({
        mutationFn: (data: GuideFormData) => api.createGuide(data), // We need to add this to api.ts
        onSuccess: () => {
            setIsCreating(false)
            queryClient.invalidateQueries({ queryKey: ['guides'] })
            setFormData({ name: '', description: '', type: 'PATTERN', rules: [] })
        },
    })

    const deleteMutation = useMutation({
        mutationFn: (id: string) => api.deleteGuide(id), // We need to add this to api.ts
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['guides'] })
        },
    })

    // Helper to render rule input fields based on type
    const renderRuleInputs = () => {
        switch (formData.type) {
            case 'PATTERN':
                return (
                    <div className="rule-input-group">
                        <input
                            type="text"
                            className="input"
                            placeholder="정규식 (Regex)"
                            value={ruleInput.regex || ''}
                            onChange={e => setRuleInput({ ...ruleInput, regex: e.target.value })}
                        />
                        <input
                            type="text"
                            className="input"
                            placeholder="패턴 텍스트 (Meaning)"
                            value={ruleInput.pattern_text || ''}
                            onChange={e => setRuleInput({ ...ruleInput, pattern_text: e.target.value })}
                        />
                        <input
                            type="text"
                            className="input"
                            placeholder="예시 (Example)"
                            value={ruleInput.example || ''}
                            onChange={e => setRuleInput({ ...ruleInput, example: e.target.value })}
                        />
                    </div>
                )
            case 'EXPRESSION':
                return (
                    <div className="rule-input-group">
                        <input
                            type="text"
                            className="input"
                            placeholder="대상 (Target) - 예: 금액"
                            value={ruleInput.target || ''}
                            onChange={e => setRuleInput({ ...ruleInput, target: e.target.value })}
                        />
                        <input
                            type="text"
                            className="input"
                            placeholder="표준 형식 (Standard)"
                            value={ruleInput.standard_format || ''}
                            onChange={e => setRuleInput({ ...ruleInput, standard_format: e.target.value })}
                        />
                    </div>
                )
            case 'FORBIDDEN_PHRASE':
                return (
                    <div className="rule-input-group">
                        <input
                            type="text"
                            className="input"
                            placeholder="금지 표현 (Phrase)"
                            value={ruleInput.phrase || ''}
                            onChange={e => setRuleInput({ ...ruleInput, phrase: e.target.value })}
                        />
                        <input
                            type="text"
                            className="input"
                            placeholder="이유 (Reason)"
                            value={ruleInput.reason || ''}
                            onChange={e => setRuleInput({ ...ruleInput, reason: e.target.value })}
                        />
                    </div>
                )
            default:
                return <p className="text-muted">설정 가능한 규칙 필드가 없습니다.</p>
        }
    }

    const handleCreate = () => {
        // Add current rule input to rules
        const finalData = {
            ...formData,
            rules: [{ rule_content: ruleInput }]
        }
        createMutation.mutate(finalData)
    }

    return (
        <div className="layout">
            <div className="main-content">
                <header className="header" style={{ marginBottom: '2rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <button className="btn btn-secondary" onClick={() => navigate('/')}>
                            <ArrowLeft size={16} /> 대시보드
                        </button>
                        <h1>가이드 관리</h1>
                    </div>
                    <button
                        className="btn btn-primary"
                        onClick={() => setIsCreating(true)}
                        disabled={isCreating}
                    >
                        <Plus size={16} /> 새 가이드 추가
                    </button>
                </header>

                <div className="container">
                    {/* Create Form */}
                    {isCreating && (
                        <div className="card" style={{ marginBottom: '2rem', border: '2px solid var(--primary)' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                                <h3>새 가이드 생성</h3>
                                <button className="btn btn-sm btn-secondary" onClick={() => setIsCreating(false)}>
                                    <X size={16} />
                                </button>
                            </div>

                            <div style={{ display: 'grid', gap: '1rem' }}>
                                <div>
                                    <label className="label">가이드 명</label>
                                    <input
                                        className="input"
                                        value={formData.name}
                                        onChange={e => setFormData({ ...formData, name: e.target.value })}
                                    />
                                </div>
                                <div>
                                    <label className="label">설명</label>
                                    <input
                                        className="input"
                                        value={formData.description}
                                        onChange={e => setFormData({ ...formData, description: e.target.value })}
                                    />
                                </div>
                                <div>
                                    <label className="label">유형</label>
                                    <select
                                        className="input"
                                        value={formData.type}
                                        onChange={e => {
                                            setFormData({ ...formData, type: e.target.value })
                                            setRuleInput({}) // Reset rule input on type change
                                        }}
                                    >
                                        {GUIDE_TYPES.map(t => (
                                            <option key={t.value} value={t.value}>{t.label}</option>
                                        ))}
                                    </select>
                                </div>

                                <div style={{ background: '#f8fafc', padding: '1rem', borderRadius: '0.5rem' }}>
                                    <h4 style={{ marginBottom: '0.5rem' }}>규칙 설정</h4>
                                    {renderRuleInputs()}
                                </div>

                                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem' }}>
                                    <button className="btn btn-secondary" onClick={() => setIsCreating(false)}>취소</button>
                                    <button className="btn btn-primary" onClick={handleCreate}>
                                        {createMutation.isPending ? '저장 중...' : '저장'}
                                    </button>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Guide List */}
                    <div style={{ display: 'grid', gap: '1rem' }}>
                        {guides.map((guide: Guide) => (
                            <div key={guide.id} className="card">
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                    <div>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
                                            <h3 style={{ fontSize: '1.125rem' }}>{guide.name}</h3>
                                            <span className="badge badge-processing">
                                                {GUIDE_TYPES.find(t => t.value === guide.type)?.label || guide.type}
                                            </span>
                                        </div>
                                        <p style={{ color: 'var(--text-muted)' }}>{guide.description || '설명 없음'}</p>
                                    </div>
                                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                                        <button className="btn btn-sm btn-secondary">
                                            <Edit2 size={14} />
                                        </button>
                                        <button
                                            className="btn btn-sm btn-danger-outline"
                                            onClick={() => {
                                                if (confirm("정말 삭제하시겠습니까?")) deleteMutation.mutate(guide.id)
                                            }}
                                        >
                                            <Trash2 size={14} />
                                        </button>
                                    </div>
                                </div>

                                {/* Rule Preview (Optional) */}
                                <div style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid var(--border)' }}>
                                    <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
                                        포함된 규칙 수: {guide.rule_count || 0}개
                                    </div>
                                </div>
                            </div>
                        ))}

                        {guides.length === 0 && !isCreating && (
                            <div className="empty-state">
                                등록된 가이드가 없습니다.
                            </div>
                        )}
                    </div>
                </div>
            </div>
            <style>{`
          .label { display: block; font-weight: 500; margin-bottom: 0.25rem; }
          .rule-input-group { display: grid; gap: 0.5rem; }
      `}</style>
        </div>
    )
}
