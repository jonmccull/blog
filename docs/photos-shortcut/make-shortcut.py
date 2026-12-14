#!/usr/bin/env python3
"""Writes the Add to Photos shortcut (docs/photos-shortcut/) as an unsigned .shortcut plist.

Flow: share photos from the Photos app (or pick them) -> ask for a location -> create a draft
release on jonmccull/blog -> convert each photo to JPEG keeping its metadata and upload it as a
release asset -> send a repository_dispatch "photos" with the release id -> notify.

When no image arrives, it opens the photo picker. That is the Mac route: for some photos Photos on
the Mac shares a file:// link to a temporary export in its own container, not an image, so the
image-only input arrives empty (probed 2026-12-14: input_count=0; with links allowed, one URL item
into ShareKit-Exports/ that Get Images finds nothing in and Get Contents of URL may not open,
"operation not permitted"). It stops, sending nothing, when no photo is picked or an upload
gets no asset back, so the workflow is never started on an empty release.
Sign with: shortcuts sign --mode anyone --input <unsigned> --output <signed>
"""
import plistlib, sys, uuid

REPO = 'jonmccull/blog'
OBJ = '￼'

def uid():
    return str(uuid.uuid4()).upper()

def out_ref(action_uuid, name):
    return {'Type': 'ActionOutput', 'OutputUUID': action_uuid, 'OutputName': name}

def var_ref(name):
    return {'Type': 'Variable', 'VariableName': name}

INPUT_REF = {'Type': 'ExtensionInput'}

def attachment(ref):
    return {'Value': ref, 'WFSerializationType': 'WFTextTokenAttachment'}

def text(*parts):
    """parts: str or ref dict; builds a WFTextTokenString with the refs inlined."""
    s, ranges = '', {}
    for p in parts:
        if isinstance(p, str):
            s += p
        else:
            ranges[f'{{{len(s)}, 1}}'] = p
            s += OBJ
    value = {'string': s}
    if ranges:
        value['attachmentsByRange'] = ranges
    return {'Value': value, 'WFSerializationType': 'WFTextTokenString'}

def dict_value(items):
    """items: list of (key, value) where value is a text() token, True/False, or a nested list."""
    out = []
    for k, v in items:
        if isinstance(v, bool):
            out.append({'WFItemType': 4, 'WFKey': text(k),
                        'WFValue': {'Value': v, 'WFSerializationType': 'WFNumberSubstitutableState'}})
        elif isinstance(v, list):
            out.append({'WFItemType': 1, 'WFKey': text(k), 'WFValue': dict_value(v)})
        else:
            out.append({'WFItemType': 0, 'WFKey': text(k), 'WFValue': v})
    return {'Value': {'WFDictionaryFieldValueItems': out}, 'WFSerializationType': 'WFDictionaryFieldValue'}

def action(ident, **params):
    return {'WFWorkflowActionIdentifier': ident, 'WFWorkflowActionParameters': params}

def has_no_value(ref):
    """WFInput of an If action that tests ref for 'does not have any value' (condition 101)."""
    return {'Type': 'Variable', 'Variable': attachment(ref)}

def stop_with(message, *parts):
    """A notification saying why, then Stop This Shortcut."""
    return [action('is.workflow.actions.notification', WFNotificationActionTitle=text('Add to Photos'),
                   WFNotificationActionBody=text(message, *parts)),
            action('is.workflow.actions.exit')]

def gh_headers(extra=()):
    items = [('Authorization', text('Bearer ', var_ref('Token'))),
             ('Accept', text('application/vnd.github+json')),
             ('X-GitHub-Api-Version', text('2022-11-28'))]
    items.extend(extra)
    return dict_value(items)

actions = []
u_token, u_ask, u_count, u_fmt, u_create, u_id = (uid() for _ in range(6))
u_convert, u_upload, u_dispatch = (uid() for _ in range(3))
u_pick, u_url = uid(), uid()
group, g_input, g_none, g_upload = uid(), uid(), uid(), uid()
PHOTOS = var_ref('Photos')

actions += [
    action('is.workflow.actions.comment', WFCommentActionText=(
        'Add to Photos (jonm.cc). Share one or more photos to this shortcut, or run it and pick them.\n\n'
        'One-time setup: replace the text in the next action with a GitHub fine-grained token for '
        f'{REPO} with Contents: read and write. Everything else is wired.')),
    action('is.workflow.actions.gettext', UUID=u_token, WFTextActionText=text('PASTE-GITHUB-TOKEN-HERE')),
    action('is.workflow.actions.setvariable', WFVariableName='Token', WFInput=attachment(out_ref(u_token, 'Text'))),
    # 0. The photos: the shared images, or the picker when none arrived (the Mac's Photos share, or
    #    a run from the Shortcuts app or menu bar). Stop if still none, before anything is created.
    action('is.workflow.actions.conditional', GroupingIdentifier=g_input, WFControlFlowMode=0,
           WFCondition=101, WFInput=has_no_value(INPUT_REF)),
    action('is.workflow.actions.selectphoto', UUID=u_pick, WFSelectMultiplePhotos=True),
    action('is.workflow.actions.setvariable', WFVariableName='Photos', WFInput=attachment(out_ref(u_pick, 'Photos'))),
    action('is.workflow.actions.conditional', GroupingIdentifier=g_input, WFControlFlowMode=1),
    action('is.workflow.actions.setvariable', WFVariableName='Photos', WFInput=attachment(INPUT_REF)),
    action('is.workflow.actions.conditional', GroupingIdentifier=g_input, WFControlFlowMode=2),
    action('is.workflow.actions.conditional', GroupingIdentifier=g_none, WFControlFlowMode=0,
           WFCondition=101, WFInput=has_no_value(PHOTOS)),
    *stop_with('No photos arrived, so nothing was sent.'),
    action('is.workflow.actions.conditional', GroupingIdentifier=g_none, WFControlFlowMode=2),
    action('is.workflow.actions.ask', UUID=u_ask, WFInputType='Text',
           WFAskActionPrompt=text('Where were these taken? Leave empty to fill it in on the pull request.'),
           WFAskActionDefaultAnswer=text('')),
    action('is.workflow.actions.setvariable', WFVariableName='Location', WFInput=attachment(out_ref(u_ask, 'Provided Input'))),
    action('is.workflow.actions.count', UUID=u_count, WFCountType='Items', Input=attachment(PHOTOS)),
    # The Current Date variable inline in the date field, as the Shortcuts app writes it. A separate
    # Date action piped in as an attachment came out empty on the phone ("photo--1.jpg", tag
    # "photos-inbox-"); the workflow names such files from the EXIF date anyway.
    action('is.workflow.actions.format.date', UUID=u_fmt, WFDateFormatStyle='Custom', WFDateFormat='yyyyMMdd-HHmmss',
           WFDate=text({'Type': 'CurrentDate'})),
    # 1. A draft release: no tag is made, so the originals never enter git history.
    action('is.workflow.actions.downloadurl', UUID=u_create,
           WFURL=text(f'https://api.github.com/repos/{REPO}/releases'),
           WFHTTPMethod='POST', WFHTTPBodyType='JSON', WFHTTPHeaders=gh_headers(),
           WFJSONValues=dict_value([
               ('tag_name', text('photos-inbox-', out_ref(u_fmt, 'Formatted Date'))),
               ('name', text('Photos inbox ', out_ref(u_fmt, 'Formatted Date'))),
               ('body', text('Originals from the Add to Photos shortcut; the photos workflow deletes this release once the pull request is open. Location: ', var_ref('Location'))),
               ('draft', True),
           ])),
    action('is.workflow.actions.getvalueforkey', UUID=u_id, WFGetDictionaryValueType='Value',
           WFDictionaryKey='id', WFInput=attachment(out_ref(u_create, 'Contents of URL'))),
    action('is.workflow.actions.setvariable', WFVariableName='ReleaseID', WFInput=attachment(out_ref(u_id, 'Dictionary Value'))),
    # 2. Each photo: JPEG with its metadata kept (the captions come from the EXIF), uploaded as an
    #    asset named by the batch's time and the photo's place in it. A photo shared from the Photos
    #    app carries no file name (Get Name gave "" on the first real run, and GitHub called the
    #    asset default.jpg), so the camera's name is not used; the pull request is where to rename.
    #    Quality 0.9: 1.0 made a 45 MB file of a 20 MP shot, and the workflow resizes to 3000px anyway.
    action('is.workflow.actions.repeat.each', GroupingIdentifier=group, WFControlFlowMode=0, WFInput=attachment(PHOTOS)),
    action('is.workflow.actions.image.convert', UUID=u_convert, WFInput=attachment(var_ref('Repeat Item')),
           WFImageFormat='JPEG', WFImageCompressionQuality=0.9, WFImagePreserveMetadata=True),
    action('is.workflow.actions.downloadurl', UUID=u_upload,
           WFURL=text(f'https://uploads.github.com/repos/{REPO}/releases/', var_ref('ReleaseID'), '/assets?name=photo-', out_ref(u_fmt, 'Formatted Date'), '-', var_ref('Repeat Index'), '.jpg'),
           WFHTTPMethod='POST', WFHTTPBodyType='File',
           WFHTTPHeaders=gh_headers([('Content-Type', text('image/jpeg'))]),
           WFRequestVariable=attachment(out_ref(u_convert, 'Converted Image'))),
    # Get Contents of URL does not fail on an HTTP error, so check for the asset GitHub returns. On a
    # failure the draft release is left for the workflow's manual re-run (README) and nothing is sent.
    action('is.workflow.actions.getvalueforkey', UUID=u_url, WFGetDictionaryValueType='Value',
           WFDictionaryKey='browser_download_url', WFInput=attachment(out_ref(u_upload, 'Contents of URL'))),
    action('is.workflow.actions.conditional', GroupingIdentifier=g_upload, WFControlFlowMode=0,
           WFCondition=101, WFInput=has_no_value(out_ref(u_url, 'Dictionary Value'))),
    *stop_with('Photo ', var_ref('Repeat Index'), ' did not upload, so nothing was sent. GitHub said: ',
               out_ref(u_upload, 'Contents of URL')),
    action('is.workflow.actions.conditional', GroupingIdentifier=g_upload, WFControlFlowMode=2),
    action('is.workflow.actions.repeat.each', GroupingIdentifier=group, WFControlFlowMode=2),
    # 3. Tell the photos workflow which release to ingest.
    action('is.workflow.actions.downloadurl', UUID=u_dispatch,
           WFURL=text(f'https://api.github.com/repos/{REPO}/dispatches'),
           WFHTTPMethod='POST', WFHTTPBodyType='JSON', WFHTTPHeaders=gh_headers(),
           WFJSONValues=dict_value([
               ('event_type', text('photos')),
               ('client_payload', [
                   ('release_id', text(var_ref('ReleaseID'))),
                   ('location', text(var_ref('Location'))),
               ]),
           ])),
    action('is.workflow.actions.notification', WFNotificationActionTitle=text('Add to Photos'),
           WFNotificationActionBody=text('Sent ', out_ref(u_count, 'Count'), ' to jonm.cc. A pull request opens in a couple of minutes.')),
]

workflow = {
    'WFWorkflowName': 'Add to Photos',
    'WFWorkflowClientVersion': '2607.0.3',
    'WFWorkflowMinimumClientVersion': 900,
    'WFWorkflowMinimumClientVersionString': '900',
    'WFWorkflowIcon': {'WFWorkflowIconStartColor': 463140863, 'WFWorkflowIconGlyphNumber': 59511},
    # Import asks for the token, so a re-import never needs the shortcut opened and edited.
    'WFWorkflowImportQuestions': [{'ActionIndex': 1, 'Category': 'Parameter', 'ParameterKey': 'WFTextActionText',
                                   'Text': 'Paste the GitHub token (fine-grained, jonmccull/blog, Contents: read and write).',
                                   'DefaultValue': ''}],
    'WFWorkflowTypes': ['ActionExtension'],
    'WFWorkflowInputContentItemClasses': ['WFImageContentItem'],
    'WFWorkflowHasShortcutInputVariables': True,
    'WFWorkflowHasOutputFallback': False,
    'WFWorkflowActions': actions,
}

out = sys.argv[1]
with open(out, 'wb') as f:
    plistlib.dump(workflow, f)
print(f'wrote {out}: {len(actions)} actions')
