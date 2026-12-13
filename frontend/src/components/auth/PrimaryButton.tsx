import { Loader2 } from "lucide-react";

interface PrimaryButtonProps {
  children: string;
  isLoading: boolean;
  loadingLabel: string;
}

export function PrimaryButton({
  children,
  isLoading,
  loadingLabel,
}: PrimaryButtonProps) {
  return (
    <button
      type="submit"
      disabled={isLoading}
      className="flex h-11 w-full items-center justify-center gap-2 rounded-lg bg-brand px-4 text-sm font-medium text-white transition-colors hover:bg-brand-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40 disabled:cursor-not-allowed disabled:opacity-60"
    >
      {isLoading && <Loader2 size={16} className="animate-spin" />}
      {isLoading ? loadingLabel : children}
    </button>
  );
}
