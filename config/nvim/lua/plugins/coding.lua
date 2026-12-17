return {
  { "nvim-treesitter/nvim-treesitter", build = ":TSUpdate", lazy = false, config = function()
    local parsers = { "bash", "c", "cpp", "css", "html", "java", "javascript", "json", "lua", "markdown", "markdown_inline", "python", "query", "regex", "toml", "tsx", "typescript", "vim", "vimdoc", "yaml" }
    require("nvim-treesitter").setup({})
    require("nvim-treesitter").install({ "java" })
    vim.api.nvim_create_autocmd("FileType", {
      pattern = parsers,
      callback = function(args)
        if pcall(vim.treesitter.start, args.buf) then return end
      end,
    })
  end },
  { "neovim/nvim-lspconfig", event = { "BufReadPre", "BufNewFile" }, config = function()
    local servers = {
      { name = "lua_ls", command = "lua-language-server" },
      { name = "pyright", command = "pyright-langserver" },
      { name = "ts_ls", command = "typescript-language-server" },
      { name = "bashls", command = "bash-language-server" },
      { name = "html", command = "vscode-html-language-server" },
      { name = "cssls", command = "vscode-css-language-server" },
      { name = "jsonls", command = "vscode-json-language-server" },
      { name = "yamlls", command = "yaml-language-server" },
    }
    for _, server in ipairs(servers) do
      if vim.fn.executable(server.command) == 1 then
        vim.lsp.enable(server.name)
      end
    end
  end },
  { "mfussenegger/nvim-jdtls", ft = "java" },
  { "williamboman/mason.nvim", cmd = { "Mason", "MasonInstall", "MasonUpdate" }, opts = {} },
  { "williamboman/mason-lspconfig.nvim", dependencies = { "williamboman/mason.nvim", "neovim/nvim-lspconfig" }, opts = {
    ensure_installed = {},
    automatic_enable = { exclude = { "jdtls" } },
  } },
  { "stevearc/conform.nvim", event = { "BufWritePre" }, cmd = { "ConformInfo" }, opts = {
    format_on_save = function(bufnr)
      if vim.g.disable_autoformat or vim.b[bufnr].disable_autoformat then return end
      return { timeout_ms = 1500, lsp_format = "fallback" }
    end,
    formatters_by_ft = { lua = { "stylua" }, python = { "ruff_format" }, javascript = { "prettier" }, typescript = { "prettier" }, javascriptreact = { "prettier" }, typescriptreact = { "prettier" }, json = { "prettier" }, css = { "prettier" }, html = { "prettier" }, markdown = { "prettier" }, sh = { "shfmt" } },
  } },
}
