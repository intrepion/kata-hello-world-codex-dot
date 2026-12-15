use super::HelloWorld;
use gpui_kit::{
    AppContext, Bounds, Point, TestAppContext, VisualTestContext, WindowBounds, WindowOptions, px,
    size,
};

#[gpui::test]
fn greeting_view_renders_again_after_resize(cx: &mut TestAppContext) {
    let initial = size(px(480.), px(300.));
    let (window, greeting) = cx.update(|app| {
        gpui_kit::init(app);
        gpui_kit::open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(Bounds {
                    origin: Point::default(),
                    size: initial,
                })),
                ..WindowOptions::default()
            },
            app,
            |_, app| app.new(|_| HelloWorld),
        )
        .expect("the greeting should open in a GPUI test window")
    });
    assert_eq!(cx.windows().len(), 1);
    let mut visual = VisualTestContext::from_window(window, cx);
    visual.update(|window, app| {
        window.refresh();
        window.draw(app).clear(app);
        assert_eq!(window.viewport_size(), initial);
    });

    let resized = size(px(360.), px(480.));
    visual.simulate_resize(resized);
    visual.update(|window, app| {
        window.refresh();
        window.draw(app).clear(app);
        assert_eq!(window.viewport_size(), resized);
        window.remove_window();
    });
    drop(greeting);
    visual.run_until_parked();
    assert!(cx.windows().is_empty());
}
