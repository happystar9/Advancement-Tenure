function LoadingRows({ columnCount }) {
  return (
    <tbody>
      {[0, 1, 2, 3, 4].map((index) => (
        <tr key={index} className="border-b border-badger-100">
          <td colSpan={columnCount} className="px-7 py-3">
            <div className="h-4 animate-pulse rounded bg-badger-100" />
          </td>
        </tr>
      ))}
    </tbody>
  )
}

export default LoadingRows
