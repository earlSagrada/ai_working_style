# Pending changes (from a machine without the main source)

One line per rule: `- YYYY-MM-DD | section | rule`. On the main machine run `merge_pending.ps1 -Source <source folder>` first (dry run, then `-Apply`): it copies new skills and files changed only here into the source and lists conflicts. Then check each line below is in the source and delete it.

