import { useEffect, useState } from 'react'
import { UploadDropzone } from './components/UploadDropzone'
import { TransactionTable } from './components/TransactionTable'
import { getTransactions, uploadCsv, type Transaction } from './api/transactions'

function App() {
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getTransactions().then(setTransactions)
  }, [])

  async function handleUpload(file: File) {
    setIsUploading(true)
    setError(null)
    const result = await uploadCsv(file)
    setIsUploading(false)

    if (!result.ok) {
      setError(result.error)
      return
    }
    setTransactions(await getTransactions())
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="mb-2 text-2xl font-semibold text-gray-900">PocketLedger</h1>
      <p className="mb-6 text-gray-500">
        Upload a bank statement CSV to see your parsed transactions.
      </p>

      <UploadDropzone onUpload={handleUpload} isUploading={isUploading} />

      {error && (
        <p className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
          Could not process this CSV ({error}). Try a different file.
        </p>
      )}

      <div className="mt-8">
        <TransactionTable transactions={transactions} />
      </div>
    </div>
  )
}

export default App
