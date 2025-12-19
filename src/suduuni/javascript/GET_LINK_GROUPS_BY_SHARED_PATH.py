GET_LINK_GROUPS_BY_SHARED_PATH = """(() => {
  const normalizePath = (path) =>
    path.endsWith("/") ? path : path + "/";

  const getURL = (href) => {
    try {
      return new URL(href, location.origin);
    } catch {
      return null;
    }
  };

  const getSuffix = (fullPath, rootPath) =>
    fullPath.startsWith(rootPath)
      ? fullPath.slice(rootPath.length).replace(/\/$/, "")
      : null;

  // -------- Collect internal links --------

  const links = Array.from(document.querySelectorAll("a[href]"))
    .map(a => a.href)
    .map(getURL)
    .filter(u => u && u.origin === location.origin);

  // Normalize & deduplicate paths
  const uniquePaths = Array.from(
    new Set(links.map(u => normalizePath(u.pathname)))
  );

  // -------- Build prefix map --------

  const prefixMap = new Map();

  for (const path of uniquePaths) {
    const parts = path.split("/").filter(Boolean);

    for (let i = 1; i <= parts.length; i++) {
      const prefix = "/" + parts.slice(0, i).join("/") + "/";
      if (!prefixMap.has(prefix)) {
        prefixMap.set(prefix, new Set());
      }
      prefixMap.get(prefix).add(path);
    }
  }

  // -------- Shared roots (most specific first) --------

  const sharedRoots = Array.from(prefixMap.entries())
    .filter(([_, paths]) => paths.size > 1)
    .sort((a, b) => b[0].length - a[0].length);

  // -------- Assign children uniquely --------

  const assignedPaths = new Set();
  const claimedRoots = new Set();
  const result = [];

  for (const [root, paths] of sharedRoots) {
    const children = [];

    for (const fullPath of paths) {
      if (fullPath === root) continue;
      if (assignedPaths.has(fullPath)) continue;

      // 🔴 CRITICAL FIX:
      // If this path is a parent of an already-claimed root, skip it
      let isParentOfDeeperRoot = false;
      for (const claimedRoot of claimedRoots) {
        if (claimedRoot.startsWith(fullPath)) {
          isParentOfDeeperRoot = true;
          break;
        }
      }
      if (isParentOfDeeperRoot) continue;

      const suffix = getSuffix(fullPath, root);
      if (!suffix) continue;

      children.push(suffix);
      assignedPaths.add(fullPath);
    }

    if (children.length > 0) {
      result.push({
        root,
        count: children.length,
        children
      });
      claimedRoots.add(root);
    }
  }

  return result;
})();


"""



# We valuate each dom based on content, and pass the most promising for LLM to choose
# We check the dom and if it is correct, we pass it



# Take these links and return the one



# Take most promising shared link roots based on keyword => pass only these
# Check all the child links
# Create a selector that takes DOM that contains these links
