"""Original Lamp pipeline entrypoint; film-private R6 anatomy compiler."""
exec(compile((D/'r6_model.py').read_text(),str(D/'r6_model.py'),'exec'))
