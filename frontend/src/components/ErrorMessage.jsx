/**
 * @param {{ message: string, onRetry?: () => void }} props
 */
export default function ErrorMessage({ message, onRetry }) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-lg bg-red-900/40 border border-red-700 p-4 text-red-300">
      <div className="flex items-center gap-2">
        <span className="text-xl">⚠️</span>
        <p className="text-sm font-medium">{message || "Ocorreu um erro inesperado."}</p>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="rounded-md bg-red-700 px-4 py-1.5 text-sm text-white hover:bg-red-600 transition-colors"
        >
          Tentar novamente
        </button>
      )}
    </div>
  );
}
