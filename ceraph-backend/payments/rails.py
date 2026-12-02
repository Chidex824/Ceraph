RAILS = (
    {
        'id': 'project_nexus',
        'name': 'Project Nexus / Nexus Global Payments',
        'state': 'participant_access_required',
        'quote_enabled': False,
        'transfer_enabled': False,
    },
    {
        'id': 'nexus_africa',
        'name': 'Nexus Africa',
        'state': 'operator_specification_required',
        'quote_enabled': False,
        'transfer_enabled': False,
    },
)


def get_rail_statuses():
    return [dict(rail) for rail in RAILS]
