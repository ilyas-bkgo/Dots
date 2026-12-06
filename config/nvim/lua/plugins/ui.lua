local config_home = vim.env.XDG_CONFIG_HOME or (vim.env.HOME .. "/.config")
local active_theme = config_home .. "/hypr/theme-active-nvim.lua"

local function palette()
  if vim.uv.fs_stat(active_theme) then
    return dofile(active_theme).colors
  end
  return require("config.palette").colors
end

local function apply_palette()
  local c = palette()
  -- Kitty makes cells matching its default background translucent.
  local editor_bg = c.bg:gsub("%x%x", function(channel)
    return ("%02x"):format(math.floor(tonumber(channel, 16) * 0.9))
  end)
  local groups = {
    Normal = { fg = c.fg, bg = editor_bg },
    NormalNC = { link = "Normal" },
    NormalFloat = { fg = c.fg, bg = c.surface },
    FloatBorder = { fg = c.accent, bg = c.surface },
    CursorLine = { bg = c.surface },
    Visual = { bg = c.surface2 },
    Search = { fg = c.bg, bg = c.yellow },
    IncSearch = { fg = c.bg, bg = c.accent },
    LineNr = { fg = c.muted },
    CursorLineNr = { fg = c.accent, bold = true },
    Comment = { fg = c.muted, italic = true },
    String = { fg = c.green },
    Function = { fg = c.accent },
    Keyword = { fg = c.purple },
    Type = { fg = c.accent2 },
    Constant = { fg = c.yellow },
    Identifier = { fg = c.fg },
    Statement = { fg = c.purple },
    DiagnosticError = { fg = c.red },
    DiagnosticWarn = { fg = c.yellow },
    DiagnosticInfo = { fg = c.accent2 },
    DiagnosticHint = { fg = c.accent },
    SignColumn = { bg = editor_bg },
    Pmenu = { fg = c.fg, bg = c.surface },
    PmenuSel = { fg = c.bg, bg = c.accent },
    IblIndent = { fg = c.surface2 },
    RainbowDelimiterRed = { fg = c.red },
    RainbowDelimiterYellow = { fg = c.yellow },
    RainbowDelimiterBlue = { fg = c.accent },
    RainbowDelimiterOrange = { fg = c.accent2 },
    RainbowDelimiterGreen = { fg = c.green },
    RainbowDelimiterViolet = { fg = c.purple },
    RainbowDelimiterCyan = { fg = c.accent2 },
  }
  for name, style in pairs(groups) do
    vim.api.nvim_set_hl(0, name, style)
  end
end

local function lualine_theme()
  local c = palette()
  local function section(fg, bg, gui)
    return { fg = fg, bg = bg, gui = gui }
  end
  local function mode(accent)
    return {
      a = section(c.bg, accent, "bold"),
      b = section(c.fg, c.surface),
      c = section(c.fg, c.bg),
    }
  end
  return {
    normal = mode(c.accent),
    insert = mode(c.green),
    visual = mode(c.purple),
    replace = mode(c.red),
    command = mode(c.yellow),
    inactive = { a = section(c.muted, c.bg), b = section(c.muted, c.bg), c = section(c.muted, c.bg) },
  }
end

vim.api.nvim_create_autocmd("ColorScheme", { callback = function() vim.schedule(apply_palette) end })
vim.api.nvim_create_autocmd("VimEnter", { once = true, callback = function() vim.schedule(apply_palette) end })

return {
  { "neanias/everforest-nvim", name = "everforest", priority = 1000, config = function()
    require("everforest").setup({ background = "medium" })
    vim.cmd.colorscheme("everforest")
    apply_palette()
  end },
  {
    "goolord/alpha-nvim",
    lazy = false,
    config = function()
      local dashboard = require("alpha.themes.dashboard")
      dashboard.section.buttons.val = {
        dashboard.button("e", "New file", "<cmd>ene<CR>"),
        dashboard.button("SPC f f", "Find file", "<leader>ff"),
        dashboard.button("SPC f r", "Recent files", "<leader>fr"),
        dashboard.button("q", "Quit", "<cmd>qa<CR>"),
      }
      require("alpha").setup(dashboard.config)
    end,
  },
  { "nvim-lualine/lualine.nvim", dependencies = { "nvim-tree/nvim-web-devicons" }, opts = { options = { theme = lualine_theme(), globalstatus = true } } },
  { "lukas-reineke/indent-blankline.nvim", main = "ibl", event = { "BufReadPost", "BufNewFile" }, opts = {
    indent = { char = "│", highlight = { "IblIndent" } },
    scope = { enabled = true, char = "│", show_start = true, show_end = true, highlight = { "Function", "Type", "Constant", "String" } },
  } },
  { "HiPhish/rainbow-delimiters.nvim", submodules = false, config = function()
    local rainbow = require("rainbow-delimiters")
    vim.g.rainbow_delimiters = {
      strategy = { [""] = rainbow.strategy["global"] },
      query = { [""] = "rainbow-delimiters" },
      highlight = { "RainbowDelimiterRed", "RainbowDelimiterYellow", "RainbowDelimiterBlue", "RainbowDelimiterOrange", "RainbowDelimiterGreen", "RainbowDelimiterViolet", "RainbowDelimiterCyan" },
    }
  end },
  { "nvim-neo-tree/neo-tree.nvim", branch = "v3.x", cmd = "Neotree", keys = { { "<leader>e", "<cmd>Neotree toggle<CR>", desc = "File explorer" } }, dependencies = { "nvim-lua/plenary.nvim", "MunifTanjim/nui.nvim", "nvim-tree/nvim-web-devicons" }, opts = {
    filesystem = { filtered_items = { visible = true, hide_dotfiles = false, hide_gitignored = false } },
    window = { width = 32 },
  } },
  { "akinsho/toggleterm.nvim", version = "*", keys = { "<leader>rr", "<leader>rf" }, opts = { direction = "float", float_opts = { border = "curved" } } },
  { "folke/trouble.nvim", cmd = "Trouble", dependencies = { "nvim-tree/nvim-web-devicons" }, opts = {} },
  { "lewis6991/gitsigns.nvim", event = { "BufReadPre", "BufNewFile" }, opts = {} },
  { "kdheepak/lazygit.nvim", cmd = "LazyGit", dependencies = { "nvim-lua/plenary.nvim" } },
}
