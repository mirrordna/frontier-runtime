# MirrorGraph schema

## Node types
- `person`
- `project`
- `claim`
- `decision`
- `artifact`
- `task`
- `session`
- `constraint`
- `risk`
- `policy`

## Edge types
- `references`
- `belongs_to`
- `depends_on`
- `supersedes`
- `contradicts`
- `decided_by`
- `verified_by`
- `derived_from`
- `assigned_to`

## Required node fields
- `id`
- `type`
- `title`
- `summary`
- `source_path`
- `timestamp`
- `confidence`
- `processor`
- `hash`
- `status`

## Required edge fields
- `id`
- `type`
- `from`
- `to`
- `timestamp`
- `confidence`
- `source_path`
- `processor`
- `status`
