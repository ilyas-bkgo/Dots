-- Start Eclipse JDT Language Server with isolated workspace data per project.
local jdtls_bin = vim.fn.exepath("jdtls")
local local_jdtls = vim.fn.expand("~/.local/bin/jdtls")
if jdtls_bin == "" and vim.fn.executable(local_jdtls) == 1 then
  jdtls_bin = local_jdtls
end
if jdtls_bin == "" then
  vim.notify("JDTLS is missing. Run bin/install-jdtls.sh to install Eclipse JDTLS.", vim.log.levels.WARN)
  return
end

local markers = {
  "gradlew", "mvnw", "pom.xml", "build.gradle", "build.gradle.kts",
  "settings.gradle", "settings.gradle.kts", "build.xml", ".git",
}
local root_dir = vim.fs.root(0, markers)
if not root_dir then
  root_dir = vim.fn.fnamemodify(vim.api.nvim_buf_get_name(0), ":p:h")
end

local workspace_dir = vim.fn.stdpath("cache") .. "/jdtls/" .. vim.fn.sha256(root_dir):sub(1, 16)
require("jdtls").start_or_attach({
  cmd = { jdtls_bin, "-data", workspace_dir },
  root_dir = root_dir,
  settings = {
    java = {
      configuration = { updateBuildConfiguration = "interactive" },
      maven = { downloadSources = true },
    },
  },
})
