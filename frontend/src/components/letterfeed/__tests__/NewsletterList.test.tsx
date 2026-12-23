import React from "react"
import { fireEvent, render, screen, waitFor } from "@testing-library/react"
import "@testing-library/jest-dom"
import { toast } from "sonner"
import { NewsletterList } from "../NewsletterList"
import { Newsletter } from "@/lib/api"

jest.mock("sonner", () => ({ toast: { success: jest.fn(), error: jest.fn() } }))

const newsletter = (
  id: string,
  name: string,
  email: string,
  entries_count: number,
  last_received_at: string | null
): Newsletter => ({
  id,
  name,
  slug: null,
  is_active: true,
  extract_content: false,
  senders: [{ id: `s${id}`, email }],
  entries_count,
  last_received_at,
})

const newsletters = [
  newsletter("1", "Zebra", "z@animals.com", 3, "2026-12-20T10:00:00Z"),
  newsletter("2", "Écologie", "hello@vert.fr", 10, "2026-12-22T17:00:00Z"),
  newsletter("3", "Silent", "quiet@example.com", 0, null),
  newsletter("4", "apple", "news@fruit.com", 2, "2026-12-21T10:00:00Z"),
]

const renderList = (onEdit = jest.fn()) =>
  render(<NewsletterList newsletters={newsletters} onEditNewsletter={onEdit} />)

const names = () =>
  screen
    .getAllByRole("row")
    .slice(1)
    .map((row) => row.querySelector("td")?.textContent)

const sortBy = (name: string) => fireEvent.click(screen.getByRole("button", { name }))

describe("NewsletterList", () => {
  it("sorts by name first, ignoring case and accents", () => {
    renderList()
    expect(names()).toEqual(["apple", "Écologie", "Silent", "Zebra"])
    expect(screen.getByRole("columnheader", { name: "Name" })).toHaveAttribute(
      "aria-sort",
      "ascending"
    )

    sortBy("Name")
    expect(names()).toEqual(["Zebra", "Silent", "Écologie", "apple"])
  })

  it("sorts by last received, newest first, keeping empty newsletters last", () => {
    renderList()
    sortBy("Last received")
    expect(names()).toEqual(["Écologie", "apple", "Zebra", "Silent"])

    sortBy("Last received")
    expect(names()).toEqual(["Zebra", "apple", "Écologie", "Silent"])
  })

  it("sorts entry counts as numbers", () => {
    renderList()
    sortBy("Entries")
    expect(names()).toEqual(["Écologie", "Zebra", "apple", "Silent"])
  })

  it("links to the feed and edits the right newsletter", () => {
    const onEdit = jest.fn()
    renderList(onEdit)
    expect(screen.getByRole("link", { name: "Open Zebra feed" })).toHaveAttribute(
      "href",
      "/api/feeds/1"
    )
    fireEvent.click(screen.getByRole("button", { name: "Edit Zebra" }))
    expect(onEdit).toHaveBeenCalledWith(newsletters[0])
  })

  it("copies the absolute feed URL, and says so when it cannot", async () => {
    const writeText = jest.fn().mockResolvedValueOnce(undefined).mockRejectedValueOnce(new Error())
    Object.assign(navigator, { clipboard: { writeText } })
    renderList()
    const copy = screen.getByRole("button", { name: "Copy Zebra feed URL" })

    fireEvent.click(copy)
    await waitFor(() => expect(toast.success).toHaveBeenCalled())
    expect(writeText).toHaveBeenCalledWith("http://localhost/api/feeds/1")

    fireEvent.click(copy)
    await waitFor(() => expect(toast.error).toHaveBeenCalled())
  })

  it("searches names and senders, ignoring case and accents", () => {
    renderList()
    const search = (value: string) =>
      fireEvent.change(screen.getByRole("searchbox"), { target: { value } })

    search("ecolo")
    expect(names()).toEqual(["Écologie"])
    search(" FRUIT.com ")
    expect(names()).toEqual(["apple"])
    search("2026")
    expect(screen.getByText("No newsletter matches your search.")).toBeInTheDocument()
    search("")
    expect(names()).toHaveLength(4)
  })
})
