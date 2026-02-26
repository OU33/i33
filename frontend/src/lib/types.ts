export type Company = { id: string; name: string; created_at: string };
export type Membership = { id: string; company_id: string; user_id: string; role: "admin" | "accountant" | "viewer" };
export type User = { id: string; email: string; full_name: string };

export type Project = { id: string; company_id: string; name: string; code?: string | null; is_active: boolean; created_at: string };
export type Vendor = { id: string; company_id: string; name: string; tax_id?: string | null; created_at: string };
export type Category = { id: string; company_id: string; name: string; created_at: string };

export type Invoice = {
  id: string;
  company_id: string;
  project_id: string;
  vendor_id: string;
  category_id?: string | null;
  document_id?: string | null;
  invoice_number: string;
  issue_date: string;
  base_amount: string;
  vat_amount: string;
  total_amount: string;
  currency: string;
  notes?: string | null;
  source: string;
  status: string;
  created_at: string;
  updated_at: string;
};

export type LaborEmployee = {
  id: string;
  company_id: string;
  full_name: string;
  cost_per_day?: string | null;
  cost_per_hour?: string | null;
  created_at: string;
};

export type LaborTimesheet = {
  id: string;
  company_id: string;
  project_id: string;
  employee_id: string;
  work_date: string;
  days_worked?: string | null;
  hours_worked?: string | null;
  cost_amount: string;
  notes?: string | null;
  created_at: string;
};
