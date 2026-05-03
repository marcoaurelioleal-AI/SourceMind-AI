interface LoadingStateProps {
  label?: string;
}

export function LoadingState({ label = "Carregando" }: LoadingStateProps) {
  return (
    <div className="flex items-center gap-3 rounded border border-line bg-white px-4 py-3 text-sm text-ink/65">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-line border-t-leaf" />
      {label}
    </div>
  );
}
