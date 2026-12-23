"use client"

import { Rss, ExternalLink } from "lucide-react"
import { getMasterFeedUrl } from "@/lib/api"
import { CopyFeedButton } from "./CopyFeedButton"

export function MasterFeedCard() {
  const feedUrl = getMasterFeedUrl()

  return (
    <div className="mb-6 flex flex-wrap items-center gap-x-4 gap-y-1 rounded-md border px-4 py-2 text-sm">
      <h2 className="flex items-center gap-2 font-medium">
        <Rss className="size-4 text-orange-500" />
        Master Feed
      </h2>
      <p className="text-muted-foreground">
        This feed contains all entries from all your newsletters in one place.
      </p>
      <div className="flex items-center gap-1 sm:ml-auto">
        <a
          href={feedUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1 text-blue-600 hover:text-blue-800 hover:underline"
        >
          <ExternalLink className="size-3" />
          {feedUrl}
        </a>
        <CopyFeedButton feedUrl={feedUrl} label="Copy master feed URL" />
      </div>
    </div>
  )
}
