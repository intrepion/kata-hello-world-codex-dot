package com.intrepion.katahelloworld;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import android.util.TypedValue;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.TextView;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 37)
public final class MainActivityTest {
    @Test
    public void launcherRendersCenteredGreetingAtTwentyEightSp() {
        ActivityController<MainActivity> controller = Robolectric.buildActivity(MainActivity.class).setup();
        try {
            MainActivity activity = controller.get();
            ViewGroup content = activity.findViewById(android.R.id.content);
            assertEquals(1, content.getChildCount());
            assertTrue(content.getChildAt(0) instanceof TextView);
            TextView greeting = (TextView) content.getChildAt(0);
            assertEquals(activity.getString(R.string.hello_world), greeting.getText().toString());
            assertEquals("Hello, World!", greeting.getText().toString());
            assertEquals(Gravity.CENTER, greeting.getGravity());
            assertEquals(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, 28f,
                    activity.getResources().getDisplayMetrics()), greeting.getTextSize(), 0.05f);
        } finally {
            controller.pause().stop().destroy();
        }
    }
}
