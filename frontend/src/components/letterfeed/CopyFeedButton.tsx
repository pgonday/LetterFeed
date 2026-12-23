import { Copy } from "lucide-react"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"

interface CopyFeedButtonProps {
  feedUrl: string
  label: string
}

export function CopyFeedButton({ feedUrl, label }: CopyFeedButtonProps) {
  const handleCopy = async () => {
    try {
      // Undefined on plain HTTP outside localhost, which also lands in the catch.
      await navigator.clipboard.writeText(new URL(feedUrl, window.location.origin).href)
      toast.success("Feed URL copied")
    } catch {
      toast.error("Could not copy. Right-click the feed link to copy it instead.")
    }
  }

  return (
    <Button variant="ghost" size="icon" onClick={handleCopy} aria-label={label} title={label}>
      <Copy />
    </Button>
  )
}
