require("config.options")
require("config.keymaps")

-- Bootstrap lazy.nvim when network access is available.
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not vim.uv.fs_stat(lazypath) then
  local result = vim.fn.system({
    "git", "clone", "--filter=blob:none", "https://github.com/folke/lazy.nvim.git",
    "--branch=stable", lazypath,
  })
  if vim.v.shell_error ~= 0 then
    vim.api.nvim_echo({
      { "Could not install lazy.nvim (network unavailable?). ", "WarningMsg" },
      { "Retry after network access is restored.", "None" },
    }, true, {})
    return
  end
end
vim.opt.rtp:prepend(lazypath)

require("lazy").setup("plugins", {
  ui = { size = { width = 0.92, height = 0.9 }, border = "rounded" },
  change_detection = { notify = false },
  checker = { enabled = false },
  install = { colorscheme = { "everforest", "habamax" } },
})

-- Use Neo-tree as the only directory browser, with a dashboard in the main pane.
vim.api.nvim_create_autocmd("VimEnter", {
  once = true,
  callback = function()
    local args = vim.fn.argv()
    local startup_dir
    if #args == 1 and vim.fn.isdirectory(args[1]) == 1 then
      startup_dir = vim.fn.fnamemodify(args[1], ":p")
      vim.api.nvim_set_current_dir(startup_dir)
      vim.cmd("silent! enew")
      vim.cmd("Alpha")
    end

    vim.schedule(function()
      require("neo-tree.command").execute({
        action = (#args == 0 or startup_dir) and "focus" or "show",
        source = "filesystem",
        position = "left",
        dir = startup_dir,
      })
    end)
  end,
})
