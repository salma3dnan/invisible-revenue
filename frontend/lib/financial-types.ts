export type RecordData = Record<string, string | number | boolean | null>;
export type Page<T> = { items: T[]; next_offset: number | null };
export type Source = { table: string; reference: string; source_file: string; source_row: number; source_sha256: string; recorded_on: string };
export type Finding = {
  finding_id: string; rule_code: string; subject_reference: string; subject_table: string;
  investigation_status: string; priority: string; classification: string; discrepancy: string;
  suspected_exposure: string; run_id: string; reporting_date: string; detected_at: string;
  confirmed_amount: string | null; assignee: string | null;
  evidence: { source_references: Source[]; explanation: string; module: string };
};
export type Run = {
  run_id: string; reporting_date: string; rule_version: string; source_sha256: string; detected_at: string;
  status: 'completed'; summary: { finding_count: number; suspected_revenue_exposure: string }; parameters: RecordData;
};
export type Activity = { id: number; finding_id?: string; action: string; occurred_at: string;
  email: string; detail: RecordData };
export type Correction = { id: number; invoice_ref: string | null; description: string };
export type Recovery = { id: number; finding_id: string; amount: string; net_amount: string; allocation_ref: string; settled_on: string; verified_at: string };
export type Dossier = {
  case: Pick<Finding, 'finding_id' | 'rule_code' | 'subject_reference' | 'subject_table' | 'investigation_status'>;
  related: { contract: RecordData | null; customer: RecordData | null; department: string | null };
  observation: { classification: string; priority: string; suspected_exposure: string; discrepancy: string;
    expected_amount: string; actual_amount: string; run_id: string; reporting_date: string;
    rule_version: string; detected_at: string;
    evidence: { source_references: Source[]; explanation: string; recommended_action: string;
      priority_explanation: string; calculation_inputs: RecordData } };
  review: { assignee_id: number | null; confirmed_amount: string | null; due_on: string | null; confirmed_at: string | null } | null;
  events: Activity[]; reviewers: { id: number; email: string }[]; transitions: string[];
  corrections: Correction[]; recoveries: Recovery[]; verified_total: string;
  observations: Pick<Run, 'run_id' | 'reporting_date' | 'detected_at'>[];
};
export type Overview = {
  run: Run | null; suspected_exposure: string; confirmed_exposure: string; verified_recovery: string;
  outstanding_receivables: string | null; unallocated_cash: string | null; open_investigations: number;
  categories: { classification: string; count: number }[]; priority_findings: Finding[];
  recent_activity: Activity[]; latest_import_at: string | null;
};

export function money(value: string | null | undefined) {
  if (value === null || value === undefined) return '—';
  const [whole, cents = '00'] = value.split('.');
  return `MYR ${whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}.${cents.padEnd(2, '0')}`;
}

const terminology: Record<string, string> = {
  suspected_revenue_exposure: 'Suspected revenue exposure',
  unallocated_cash: 'Unallocated cash',
  outstanding_receivable: 'Outstanding receivables',
  possible_duplicate_payment: 'Possible duplicate receipt',
  invoice_overpayment: 'Invoice overpayment',
  payment_reconciliation_exception: 'Financial control exception',
};
export function label(value: string) {
  return terminology[value] ?? value.replace(/[_\.]+/g, ' ').replace(/^./, (letter) => letter.toUpperCase());
}
export function timestamp(value: string | null) {
  if (!value) return '—';
  return value.includes('T') ? `${value.slice(0, 16).replace('T', ' ')} UTC` : value;
}
