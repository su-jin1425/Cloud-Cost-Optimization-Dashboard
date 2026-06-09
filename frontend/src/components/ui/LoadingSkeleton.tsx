interface LoadingSkeletonProps {
  rows?: number;
  height?: string;
}

export function LoadingSkeleton({ rows = 4, height = 'h-10' }: LoadingSkeletonProps) {
  return (
    <div className="animate-pulse space-y-3">
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className={`${height} bg-slate-200 rounded-lg w-full`}
          style={{ opacity: 1 - i * 0.15 }}
        />
      ))}
    </div>
  );
}
