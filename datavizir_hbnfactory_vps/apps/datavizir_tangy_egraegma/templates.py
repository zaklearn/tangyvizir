"""
Templates HTML pour Tangy Form
Structure conforme à Tangerine RTI
Support RTL complet pour arabe
"""

FORM_WRAPPER = '''<tangy-form id="{form_id}" title="{title}" category="null"
  lang="{lang}"
  fullscreen-nav-align="top"
  on-open=""
  exit-clicks=""
  cycle-sequences=""
  on-change=""
  on-submit=""
  on-resubmit="">
{items}
</tangy-form>'''

FORM_ITEM = '''  <tangy-form-item id="{id}" title="{title}"
    scoring-fields=""
    custom-scoring-logic=""
    on-open=""
    on-change=""
    category="null"{incorrect_threshold}{rtl_attr}>
    <template>
{content}
    </template>
  </tangy-form-item>'''

TIMED_GRID = '''      <tangy-timed hint-text="" columns="{columns}" name="{name}" error-text="" warn-text="" class="" style="{rtl_style}" duration="{duration}" auto-stop="{auto_stop}" show-labels="" option-font-size="0.9">
{options}
      </tangy-timed>'''

OPTION = '''        <option value="{value}">{text}</option>'''

RADIO_BUTTONS = '''      <tangy-radio-buttons name="{name}" question-number="{question_number}" label="{label}" hint-text="{hint_text}" error-text="" warn-text="" class="" style="{rtl_style}">
        <option value="1" correct="">Correct</option>
        <option value="0">Incorrect</option>
        <option value="9">No response</option>
      </tangy-radio-buttons>'''

CHECKBOX_GROUP = '''      <tangy-checkbox-group name="{name}" label="{label}" style="{rtl_style}">
{options}
      </tangy-checkbox-group>'''

CHECKBOX_OPTION = '''        <option value="{value}">{text}</option>'''

TANGY_BOX = '''      <tangy-box name="{name}" class="" style="{rtl_style}">{content}</tangy-box>'''

INPUT_TEXT = '''      <tangy-input name="{name}" label="{label}" type="text" style="{rtl_style}"></tangy-input>'''

INPUT_NUMBER = '''      <tangy-input name="{name}" label="{label}" type="number" style="{rtl_style}"></tangy-input>'''

SELECT = '''      <tangy-select name="{name}" label="{label}" style="{rtl_style}">
{options}
      </tangy-select>'''

DEMOGRAPHIC_SECTION = '''      <tangy-box name="intro_instructions" class="" style="{rtl_style}"><p><em>It is important to establish a playful and relaxed rapport with the children to be assessed, via some simple initial conversation about topics of interest to the child. The child should perceive the following assessment almost as a game to be enjoyed rather than as a severe situation.</em></p></tangy-box>
      <tangy-location name="location_pupils" required="" question-number="" label="Please select below" hint-text="" error-text="" warn-text="" class="" style="{rtl_style}" show-levels="School,Group,Pupil" show-meta-data="" location-src="./assets/locations/location.json">
      </tangy-location>'''
