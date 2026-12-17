local map = vim.keymap.set
local opts = { silent = true }

map("n", "<Esc>", "<cmd>nohlsearch<CR>", opts)
map("n", "<leader>w", "<cmd>write<CR>", { desc = "Save file" })
map("n", "<leader>q", "<cmd>quit<CR>", { desc = "Quit window" })
map("n", "<leader>e", "<cmd>Neotree toggle<CR>", { desc = "Toggle file explorer" })
map("n", "<leader>ff", function() vim.api.nvim_feedkeys(":find ", "n", false) end, { desc = "Find file (type a path)" })
map("n", "<leader>fg", function()
  local query = vim.fn.input("Search text: ")
  if query ~= "" then
    vim.o.grepprg = "rg --vimgrep --smart-case"
    vim.cmd("silent grep! " .. vim.fn.shellescape(query))
    vim.cmd("copen")
  end
end, { desc = "Search in files" })
map("n", "<leader>fb", "<cmd>ls<CR>", { desc = "Open buffers" })
map("n", "<leader>fr", "<cmd>oldfiles<CR>", { desc = "Recent files" })
map("n", "<leader>gg", "<cmd>LazyGit<CR>", { desc = "Git status" })
map("n", "<leader>xx", "<cmd>Trouble diagnostics toggle<CR>", { desc = "Diagnostics" })
map("n", "<leader>rr", "<cmd>ToggleTerm direction=float<CR>", { desc = "Toggle terminal / runner" })
map("n", "<leader>rf", function()
  local file = vim.fn.expand("%:p")
  local ft = vim.bo.filetype
  local runners = {
    python = "python3", java = "java", javascript = "node", typescript = "npx tsx",
    sh = "bash", lua = "lua", go = "go run", rust = "cargo run",
  }
  if file == "" or runners[ft] == nil then
    vim.notify("No runner configured for " .. (ft ~= "" and ft or "this file"), vim.log.levels.WARN)
    return
  end
  vim.cmd("write")
  require("toggleterm.terminal").Terminal:new({
    cmd = runners[ft] .. " " .. vim.fn.shellescape(file),
    direction = "float", close_on_exit = false,
  }):toggle()
end, { desc = "Run current file" })

map("n", "<C-h>", "<C-w>h", opts)
map("n", "<C-j>", "<C-w>j", opts)
map("n", "<C-k>", "<C-w>k", opts)
map("n", "<C-l>", "<C-w>l", opts)
map("v", "<", "<gv", opts)
map("v", ">", ">gv", opts)
map("n", "<leader>f", function() vim.lsp.buf.format({ async = true }) end, { desc = "Format buffer" })
