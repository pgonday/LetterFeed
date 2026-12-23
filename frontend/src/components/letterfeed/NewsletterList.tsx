"use client"

import { useMemo, useState } from "react"
import {
  columnFilteringFeature,
  constructFilterFn,
  createColumnHelper,
  createFilteredRowModel,
  createSortedRowModel,
  globalFilteringFeature,
  rowSortingFeature,
  sortFn_basic,
  tableFeatures,
  useTable,
  type SortingState,
} from "@tanstack/react-table"
import { ArrowDown, ArrowUp, ArrowUpDown, Edit, ExternalLink } from "lucide-react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Newsletter, getFeedUrl } from "@/lib/api"
import { CopyFeedButton } from "./CopyFeedButton"

interface NewsletterListProps {
  newsletters: Newsletter[]
  onEditNewsletter: (newsletter: Newsletter) => void
}

const normalize = (value: unknown) =>
  String(value ?? "")
    .trim()
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()

// Ignores case and accents, unlike the built-in includesString.
const includesText = constructFilterFn({
  filter: (dataValue: string, filterValue: string) => dataValue.includes(filterValue),
  resolveDataValue: normalize,
  resolveFilterValue: normalize,
})

const features = tableFeatures({
  columnFilteringFeature,
  globalFilteringFeature,
  filteredRowModel: createFilteredRowModel(),
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
  sortFns: { basic: sortFn_basic },
})

const columnHelper = createColumnHelper<typeof features, Newsletter>()

const COLUMN_CLASSES: Record<string, string> = {
  name: "whitespace-normal font-medium",
  senders: "hidden md:table-cell",
  entries: "hidden sm:table-cell",
}

const SORT_ICONS = { asc: ArrowUp, desc: ArrowDown }
const ARIA_SORT = { asc: "ascending", desc: "descending" } as const

const formatDate = (date: string) =>
  new Date(date).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })

const createColumns = (onEdit: (newsletter: Newsletter) => void) =>
  columnHelper.columns([
    columnHelper.accessor("name", {
      header: "Name",
      sortFn: (a, b) =>
        a.original.name.localeCompare(b.original.name, undefined, {
          sensitivity: "base",
          numeric: true,
        }),
    }),
    columnHelper.accessor((newsletter) => newsletter.senders.map((s) => s.email).join(" "), {
      id: "senders",
      header: "Senders",
      enableSorting: false,
      cell: ({ row }) => (
        <div className="flex flex-wrap gap-1">
          {row.original.senders.map((sender) => (
            <Badge key={sender.id} variant="secondary">
              {sender.email}
            </Badge>
          ))}
        </div>
      ),
    }),
    columnHelper.accessor("entries_count", {
      id: "entries",
      header: "Entries",
      enableGlobalFilter: false,
      sortFn: "basic",
      sortDescFirst: true,
    }),
    // ISO dates in UTC, so they sort as text.
    columnHelper.accessor((newsletter) => newsletter.last_received_at ?? undefined, {
      id: "last_received",
      header: "Last received",
      enableGlobalFilter: false,
      sortFn: "basic",
      sortDescFirst: true,
      sortUndefined: "last",
      cell: ({ row }) =>
        row.original.last_received_at ? formatDate(row.original.last_received_at) : "Never",
    }),
    columnHelper.display({
      id: "actions",
      header: () => <span className="sr-only">Actions</span>,
      cell: ({ row }) => {
        const { name } = row.original
        const feedUrl = getFeedUrl(row.original)
        return (
          <div className="flex justify-end">
            <Button variant="ghost" size="icon" asChild>
              <a
                href={feedUrl}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`Open ${name} feed`}
                title={`Open ${name} feed`}
              >
                <ExternalLink />
              </a>
            </Button>
            <CopyFeedButton feedUrl={feedUrl} label={`Copy ${name} feed URL`} />
            <Button
              variant="ghost"
              size="icon"
              onClick={() => onEdit(row.original)}
              aria-label={`Edit ${name}`}
              title={`Edit ${name}`}
            >
              <Edit />
            </Button>
          </div>
        )
      },
    }),
  ])

export function NewsletterList({ newsletters, onEditNewsletter }: NewsletterListProps) {
  const [sorting, setSorting] = useState<SortingState>([{ id: "name", desc: false }])
  const [search, setSearch] = useState("")
  const columns = useMemo(() => createColumns(onEditNewsletter), [onEditNewsletter])

  const table = useTable({
    features,
    data: newsletters,
    columns,
    getRowId: (newsletter) => newsletter.id,
    enableSortingRemoval: false,
    onSortingChange: setSorting,
    globalFilterFn: includesText,
    onGlobalFilterChange: setSearch,
    state: { sorting, globalFilter: search },
  })
  const rows = table.getRowModel().rows

  return (
    <div className="flex flex-col gap-4">
      <Input
        type="search"
        value={search}
        onChange={(event) => table.setGlobalFilter(event.target.value)}
        placeholder="Search by name or sender"
        aria-label="Search newsletters"
        className="max-w-sm"
      />
      <div className="rounded-md border">
        <Table>
          <TableHeader>
            {table.getHeaderGroups().map((headerGroup) => (
              <TableRow key={headerGroup.id}>
                {headerGroup.headers.map((header) => {
                  const { column } = header
                  const sorted = column.getIsSorted()
                  const SortIcon = sorted ? SORT_ICONS[sorted] : ArrowUpDown
                  return (
                    <TableHead
                      key={header.id}
                      className={COLUMN_CLASSES[column.id]}
                      aria-sort={sorted ? ARIA_SORT[sorted] : undefined}
                    >
                      {column.getCanSort() ? (
                        <Button
                          variant="ghost"
                          size="sm"
                          className="-ml-2.5"
                          onClick={column.getToggleSortingHandler()}
                        >
                          <table.FlexRender header={header} />
                          <SortIcon />
                        </Button>
                      ) : (
                        <table.FlexRender header={header} />
                      )}
                    </TableHead>
                  )
                })}
              </TableRow>
            ))}
          </TableHeader>
          <TableBody>
            {rows.length === 0 && (
              <TableRow>
                <TableCell colSpan={columns.length} className="h-24 text-center">
                  No newsletter matches your search.
                </TableCell>
              </TableRow>
            )}
            {rows.map((row) => (
              <TableRow key={row.id}>
                {row.getAllCells().map((cell) => (
                  <TableCell key={cell.id} className={COLUMN_CLASSES[cell.column.id]}>
                    <table.FlexRender cell={cell} />
                  </TableCell>
                ))}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  )
}
