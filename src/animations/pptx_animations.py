import os
import random
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

class PPTXAnimator:
    """
    Handles adding advanced exit/entrance animations to python-pptx shapes
    using low-level XML manipulation.
    """
    
    @staticmethod
    def _add_element(parent, tag_name, **attributes):
        element = OxmlElement(tag_name)
        for key, value in attributes.items():
            element.set(key, value)
        parent.append(element)
        return element

    @staticmethod
    def add_entrance_animation(slide, shape_id: int, anim_type: str = "fade"):
        """
        Injects real OpenXML for various entrance effects on a specific shape.
        Supported types: fade, appear, slide, zoom.
        """
        # Map styles to Preset IDs
        # 1: Fade, 2: Wipe, 3: Fly In (Slide), 11: Zoom, 13: Appear
        presets = {
            "fade": {"id": "1", "class": "entr", "subtype": "0"},
            "appear": {"id": "13", "class": "entr", "subtype": "0"},
            "slide": {"id": "3", "class": "entr", "subtype": "4"}, # 4 = From Left
            "zoom": {"id": "11", "class": "entr", "subtype": "0"}
        }
        
        config = presets.get(anim_type, presets["fade"])

        # Get or create the timing element
        timing = slide.element.xpath('./*[local-name()="timing"]')
        if not timing:
            timing = OxmlElement('p:timing')
            slide.element.append(timing)
        else:
            timing = timing[0]

        tnLst = timing.xpath('./*[local-name()="tnLst"]')
        if not tnLst:
            tnLst = OxmlElement('p:tnLst')
            timing.append(tnLst)
        else:
            tnLst = tnLst[0]

        # 1. Root Parallel Time Node
        par1 = OxmlElement('p:par')
        tnLst.append(par1)
        cTn1 = OxmlElement('p:cTn')
        cTn1.set('id', str(random.randint(1000, 9999))) # Unique ID
        cTn1.set('dur', 'indefinite')
        cTn1.set('restart', 'never')
        cTn1.set('nodeType', 'tmRoot')
        par1.append(cTn1)

        childTnLst1 = OxmlElement('p:childTnLst')
        cTn1.append(childTnLst1)

        # 2. Sequential Time Node for Click Sequence
        seq = OxmlElement('p:seq')
        seq.set('concurrent', '1')
        seq.set('nextAc', 'seek')
        childTnLst1.append(seq)

        cTn2 = OxmlElement('p:cTn')
        cTn2.set('id', str(random.randint(1000, 9999)))
        cTn2.set('dur', 'indefinite')
        cTn2.set('nodeType', 'mainSeq')
        seq.append(cTn2)

        childTnLst2 = OxmlElement('p:childTnLst')
        cTn2.append(childTnLst2)

        # 3. The Animation Parallel Node
        par2 = OxmlElement('p:par')
        childTnLst2.append(par2)

        cTn3 = OxmlElement('p:cTn')
        cTn3.set('id', str(shape_id + 100))
        cTn3.set('fill', 'hold')
        par2.append(cTn3)

        stCondLst = OxmlElement('p:stCondLst')
        cTn3.append(stCondLst)
        cond = OxmlElement('p:cond')
        cond.set('delay', '0')
        stCondLst.append(cond)

        childTnLst3 = OxmlElement('p:childTnLst')
        cTn3.append(childTnLst3)

        # 4. Target the Shape
        par3 = OxmlElement('p:par')
        childTnLst3.append(par3)

        cTn4 = OxmlElement('p:cTn')
        cTn4.set('id', str(shape_id + 200))
        cTn4.set('presetID', config["id"]) 
        cTn4.set('presetClass', config["class"])
        cTn4.set('presetSubtype', config["subtype"])
        cTn4.set('fill', 'hold')
        cTn4.set('nodeType', 'clickEffect')
        par3.append(cTn4)

        cBhvrLst = OxmlElement('p:cBhvrLst')
        cTn4.append(cBhvrLst)

        # Basic Visibility Behavior
        set_node = OxmlElement('p:set')
        cBhvrLst.append(set_node)
        cBhvr = OxmlElement('p:cBhvr')
        set_node.append(cBhvr)
        cTn5 = OxmlElement('p:cTn')
        cTn5.set('id', str(shape_id + 300))
        cTn5.set('dur', '1')
        cTn5.set('fill', 'hold')
        cBhvr.append(cTn5)
        
        tgtEl = OxmlElement('p:tgtEl')
        cBhvr.append(tgtEl)
        spTgt = OxmlElement('p:spTgt')
        spTgt.set('spid', str(shape_id))
        tgtEl.append(spTgt)

        attrNameLst = OxmlElement('p:attrNameLst')
        attrName = OxmlElement('p:attrName')
        attrName.text = 'style.visibility'
        attrNameLst.append(attrName)
        cBhvr.append(attrNameLst)

        toNode = OxmlElement('p:to')
        toNode.append(OxmlElement('p:strVal'))
        toNode[0].set('v', 'visible')
        set_node.append(toNode)

        # For Fade/Zoom/Slide, add smooth behavior if not 'appear'
        if anim_type != "appear":
            anim = OxmlElement('p:anim')
            anim.set('calcmode', 'lin')
            cBhvrLst.append(anim)
            cBhvr_anim = OxmlElement('p:cBhvr')
            anim.append(cBhvr_anim)
            cTn6 = OxmlElement('p:cTn')
            cTn6.set('id', str(shape_id + 400))
            cTn6.set('dur', '500')
            cTn6.set('fill', 'hold')
            cBhvr_anim.append(cTn6)
            
            tgtEl_anim = OxmlElement('p:tgtEl')
            cBhvr_anim.append(tgtEl_anim)
            spTgt_anim = OxmlElement('p:spTgt')
            spTgt_anim.set('spid', str(shape_id))
            tgtEl_anim.append(spTgt_anim)

            attrNameLst_anim = OxmlElement('p:attrNameLst')
            attrName_anim = OxmlElement('p:attrName')
            attrName_anim.text = 'style.opacity' if anim_type == "fade" else 'ppt_x'
            attrNameLst_anim.append(attrName_anim)
            cBhvr_anim.append(attrNameLst_anim)

        print(f"Animation XML injected for shape {shape_id} type {anim_type}")

    @staticmethod
    def apply_slide_transition(slide, transition_type="fade"):
        """
        Adds a slide transition to the given slide using XML.
        """
        transition = slide.element.xpath('./*[local-name()="transition"]')
        if not transition:
            transition = OxmlElement('p:transition')
            slide.element.append(transition)
        else:
            transition = transition[0]
            
        if transition_type == "fade":
            transition.append(OxmlElement('p:fade'))
        elif transition_type == "push":
            push = OxmlElement('p:push')
            push.set('dir', 'l')
            transition.append(push)
        elif transition_type == "zoom":
            transition.append(OxmlElement('p:zoom'))
        
        print(f"Slide transition ({transition_type}) applied.")
