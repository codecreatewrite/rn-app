# Owner-configured current class focus

## Purpose
The learner dashboard can show a single current-class topic chosen by the owner. This is separate from optional study suggestions and from Normal / Light / Pause Extras workload guidance. The app must not infer the class topic from a topic name, track label, curriculum sequence, exam weighting, or learner activity.

## Safe setup
1. In Django Admin, open **Learning tracks**.
2. Mark the owner-confirmed Current Class Learning track with **Current class track**. Only one track may be designated at a time; turn off the previous designation before marking another.
3. Confirm that the intended subject and topic are accurate, sourced, reviewed and published. Do not publish an uncertain topic just to populate the dashboard.
4. Open **Study focus and workload guidance**.
5. Select the published topic from the current-class track in **Current class topic**. The selector excludes unpublished topics, inactive subjects/tracks and topics in tracks not designated as Current Class.
6. Save and verify the learner dashboard. It should show the selected topic as **Owner-confirmed current class focus**, with links to the topic page and practice.
7. If the class focus is not yet verified, leave the selection blank. The dashboard shows a transparent empty state and learners can still browse both tracks.

## Behavior and safeguards
- Current-class focus is optional and does not change the NMCN preparation track.
- It is displayed only while the topic remains published and its subject/track remain active and the track is still designated as Current Class.
- Unpublishing/deactivating the topic or changing the track designation hides it from learners. Deleting the topic clears the optional relation.
- No learner progress, scores or personal activity determine this owner-set focus.
- It is a study pointer, not a claim that the topic is the official curriculum's next item or an exam-weighted subject.
- Optional next-step suggestions and workload modes remain separate; pausing extra practice does not remove access to the published class topic.

## Acceptance
- Owner can mark a class track, choose a published topic and save it.
- Only one track designation is accepted by the Track Admin form.
- Admin selector excludes NMCN-only, inactive and unpublished topics.
- Learner sees the selected focus with accurate track/subject/topic and safe navigation.
- Learner sees the transparent unconfigured state if no eligible focus is selected.
- Hidden/unpublished/deactivated focus never appears on the learner dashboard.
- Reviewer and learner roles cannot manage the setting; owner/superuser controls remain protected.
