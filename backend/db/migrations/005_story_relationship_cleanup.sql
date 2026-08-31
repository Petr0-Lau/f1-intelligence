UPDATE story_contents
SET relationship='UPDATE'
WHERE relationship='NEW_DEVELOPMENT';

UPDATE story_contents
SET relationship='BACKGROUND'
WHERE relationship='SAME_STORY';
