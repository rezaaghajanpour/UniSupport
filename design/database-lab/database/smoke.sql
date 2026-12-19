BEGIN;
DO $$
DECLARE n integer;
BEGIN
 SELECT count(*) INTO n FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';
 IF n <> 32 THEN RAISE EXCEPTION 'Expected 32 tables, got %',n; END IF;
 INSERT INTO persons(first_name,last_name) VALUES ('Test','Only');
 INSERT INTO academic_majors(code,name) VALUES ('TEST','Test');
 BEGIN
  INSERT INTO academic_majors(code,name) VALUES ('TEST','Duplicate');
  RAISE EXCEPTION 'Unique constraint failed';
 EXCEPTION WHEN unique_violation THEN NULL;
 END;
END $$;
ROLLBACK;
