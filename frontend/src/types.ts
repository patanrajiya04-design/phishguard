export type Verdict = "Safe" | "Suspicious" | "Malicious";

export interface Finding {
  rule_id: string;
  title: string;
  what: string;
  why: string;
  points: number;
}

export interface Report {
  analysis_id: string;
  timestamp: string;
  verdict: Verdict;
  score: number;
  sender_domain: string;
  subject: string;
  findings: Finding[];
  urls: string[];
  attachments: string[];
}

export interface Sample {
  id: string;
  file: string;
  title: string;
  description: string;
  expected_verdict: Verdict;
}
