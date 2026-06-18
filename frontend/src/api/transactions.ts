export interface Transaction {
  id: number
  date: string
  description: string
  amount_cents: number
  category: string
  is_corrected: number
  needs_review: number
}

interface UploadSuccess {
  transactions: Transaction[]
}

interface ApiError {
  error: string
}

export type UploadResult =
  | { ok: true; transactions: Transaction[] }
  | { ok: false; error: string }

export async function uploadCsv(file: File): Promise<UploadResult> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch('/api/upload', {
    method: 'POST',
    body: formData,
  })
  const body: UploadSuccess | ApiError = await response.json()

  if (!response.ok || 'error' in body) {
    return { ok: false, error: 'error' in body ? body.error : 'upload_failed' }
  }
  return { ok: true, transactions: body.transactions }
}

export async function getTransactions(): Promise<Transaction[]> {
  const response = await fetch('/api/transactions')
  const body: UploadSuccess = await response.json()
  return body.transactions
}
