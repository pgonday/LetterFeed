import React from "react"
import { render, screen } from "@testing-library/react"
import "@testing-library/jest-dom"
import Page from "../page"
import * as api from "@/lib/api"

jest.mock("@/components/withAuth", () => ({
  __esModule: true,
  default: (component: React.ComponentType) => component,
}))

jest.mock("@/hooks/useAuth", () => ({
  useAuth: () => ({ logout: jest.fn(), isAuthEnabled: false }),
}))

jest.mock("@/lib/api", () => ({
  ...jest.requireActual("@/lib/api"),
  getNewsletters: jest.fn(),
  getSettings: jest.fn(),
  getImapFolders: jest.fn(),
}))

const mockedApi = api as jest.Mocked<typeof api>

const renderPage = async (
  master_feed_enabled: boolean,
  folders: Promise<string[]> = Promise.resolve([])
) => {
  mockedApi.getImapFolders.mockReturnValue(folders)
  mockedApi.getSettings.mockResolvedValue({
    id: 1,
    imap_server: "",
    imap_username: "",
    search_folder: "INBOX",
    mark_as_read: false,
    email_check_interval: 15,
    auto_add_new_senders: false,
    master_feed_enabled,
    locked_fields: [],
  })
  mockedApi.getNewsletters.mockResolvedValue([
    {
      id: "1",
      name: "Tech Weekly",
      slug: null,
      is_active: true,
      extract_content: false,
      senders: [],
      entries_count: 0,
    },
  ])
  render(<Page />)
  expect(await screen.findByText("Tech Weekly")).toBeInTheDocument()
}

describe("Home page", () => {
  it("shows the master feed when it is on", async () => {
    await renderPage(true)
    expect(screen.getByText("Master Feed")).toBeInTheDocument()
  })

  it("hides the master feed when it is off", async () => {
    await renderPage(false)
    expect(screen.queryByText("Master Feed")).not.toBeInTheDocument()
  })

  it("does not wait for the mail server", async () => {
    await renderPage(true, new Promise(() => {}))
    expect(screen.getByText("Master Feed")).toBeInTheDocument()
  })
})
