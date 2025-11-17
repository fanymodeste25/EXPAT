import Link from 'next/link'
import { MagnifyingGlassIcon, BriefcaseIcon, GlobeAltIcon, CheckCircleIcon } from '@heroicons/react/24/outline'

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white">
        <div className="container mx-auto px-4 py-20 sm:py-32">
          <div className="max-w-4xl mx-auto text-center">
            <h1 className="text-4xl sm:text-6xl font-bold mb-6">
              Your Gateway to International Career Opportunities
            </h1>
            <p className="text-xl sm:text-2xl mb-8 text-primary-100">
              Connect with global employers seeking talented expatriates. Find jobs with visa sponsorship and relocation support.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/jobs" className="btn btn-primary text-lg px-8 py-3 bg-white text-primary-600 hover:bg-gray-100">
                Find Jobs
              </Link>
              <Link href="/register?type=candidate" className="btn btn-outline text-lg px-8 py-3 border-white text-white hover:bg-white/10">
                Create Profile
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl sm:text-4xl font-bold text-center mb-12">
            Why Choose EXPAT?
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <GlobeAltIcon className="w-8 h-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-bold mb-2">International Focus</h3>
              <p className="text-gray-600">
                Specialized in expatriate positions with visa sponsorship and relocation packages
              </p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <BriefcaseIcon className="w-8 h-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-bold mb-2">Smart Matching</h3>
              <p className="text-gray-600">
                AI-powered matching system connects you with jobs that fit your skills and goals
              </p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <CheckCircleIcon className="w-8 h-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-bold mb-2">Verified Employers</h3>
              <p className="text-gray-600">
                All recruiters are verified to ensure legitimate opportunities and safe applications
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl sm:text-4xl font-bold text-center mb-12">
            How It Works
          </h2>
          <div className="max-w-4xl mx-auto">
            <div className="space-y-8">
              <div className="flex gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center font-bold">
                  1
                </div>
                <div>
                  <h3 className="text-xl font-bold mb-2">Create Your Profile</h3>
                  <p className="text-gray-600">
                    Sign up and complete your profile with your skills, experience, and relocation preferences
                  </p>
                </div>
              </div>
              <div className="flex gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center font-bold">
                  2
                </div>
                <div>
                  <h3 className="text-xl font-bold mb-2">Get Matched</h3>
                  <p className="text-gray-600">
                    Our AI system matches you with international opportunities that fit your profile
                  </p>
                </div>
              </div>
              <div className="flex gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center font-bold">
                  3
                </div>
                <div>
                  <h3 className="text-xl font-bold mb-2">Apply & Connect</h3>
                  <p className="text-gray-600">
                    Apply directly to jobs and communicate with verified recruiters
                  </p>
                </div>
              </div>
              <div className="flex gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center font-bold">
                  4
                </div>
                <div>
                  <h3 className="text-xl font-bold mb-2">Start Your Adventure</h3>
                  <p className="text-gray-600">
                    Get hired and begin your international career with full relocation support
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600 text-white">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-3xl sm:text-4xl font-bold mb-6">
            Ready to Start Your International Career?
          </h2>
          <p className="text-xl mb-8 text-primary-100">
            Join thousands of professionals who found their dream job abroad
          </p>
          <Link href="/register?type=candidate" className="btn btn-primary text-lg px-8 py-3 bg-white text-primary-600 hover:bg-gray-100">
            Get Started Now
          </Link>
        </div>
      </section>
    </div>
  )
}
