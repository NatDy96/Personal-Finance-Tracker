import type { Transaction } from '../api/transactions'

type Props = {
  transactions: Transaction[]
}

function formatDollars(cents: number): string {
  return (cents / 100).toLocaleString('en-AU', { style: 'currency', currency: 'AUD' })
}

export function TransactionTable({ transactions }: Props) {
  if (transactions.length === 0) {
    return <p className="text-gray-500">No transactions yet. Upload a CSV to get started.</p>
  }

  return (
    <table className="w-full table-auto border-collapse text-left text-sm">
      <thead>
        <tr className="border-b border-gray-200 text-gray-500">
          <th className="py-2 pr-4">Date</th>
          <th className="py-2 pr-4">Description</th>
          <th className="py-2 pr-4">Amount</th>
          <th className="py-2 pr-4">Category</th>
        </tr>
      </thead>
      <tbody>
        {transactions.map((transaction) => (
          <tr key={transaction.id} className="border-b border-gray-100">
            <td className="py-2 pr-4">{transaction.date}</td>
            <td className="py-2 pr-4">{transaction.description}</td>
            <td className="py-2 pr-4">{formatDollars(transaction.amount_cents)}</td>
            <td className="py-2 pr-4">
              <span className="rounded-full bg-gray-100 px-2 py-1 text-xs">
                {transaction.category}
              </span>
              {transaction.needs_review === 1 && (
                <span className="ml-2 rounded-full bg-amber-100 px-2 py-1 text-xs text-amber-700">
                  Needs review
                </span>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
